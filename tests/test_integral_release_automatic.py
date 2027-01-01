import importlib.util
import json
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "automatic", ROOT / "deploy/integral_release_automatic.py"
)
automatic = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(automatic)


class AutomaticReleaseCleanup(unittest.TestCase):
    def setUp(self):
        self.linux = Mock()
        self.linux.FINALIZATION_STATE = Path("/managed/finalization.json")
        self.linux.STATE = Path("/state")
        self.linux.CONTROL = Path("/managed")
        self.linux.MIN_FINALIZED_FREE_BYTES = 36 * 1024**3
        self.linux._same_identity.side_effect = lambda a, b: a == b
        self.active = {"release_id": "active", "package_digest": "1" * 64}
        self.state = {
            "schema": "vwgm-release-finalization-state-v1",
            "status": "pending",
            "release": self.active,
            "activated_at": "2026-11-28T02:00:00+00:00",
            "adopted": False,
        }
        self.linux.jsonfile.return_value = self.state
        self.linux.current_release_identity.return_value = self.active
        self.linux.require_pending_finalization.return_value = False
        self.linux.build_finalization_plan.return_value = {"objects": [], "projected_free_bytes": 0}
        self.linux.guard = Mock()
        self.linux._write_finalization_audit.return_value = {"recorded_at": "now"}
        self.lock = []

        @contextmanager
        def lock():
            self.lock.append("locked")
            yield self.linux.guard
            self.lock.append("released")

        self.linux.global_lock.side_effect = lock
        self.context = {
            "active": self.active,
            "journal": {"activated_at": self.state["activated_at"]},
            "previous": {"path": "/managed/production/releases/previous", "package_digest": "2" * 64},
        }
        self.live = patch.object(automatic, "live_context", return_value=self.context)
        self.mock_live = self.live.start()
        self.addCleanup(self.live.stop)
        self.plan = {"objects": [{"kind": "buildkit_cache", "id": "somecache"}], "proof_created_at": "now"}
        self.inventory = {
            "build_cache": [],
            "containers": [],
            "host_mount_sources": [],
        }

    def test_no_evidence_leaves_state_and_files_alone(self):
        with patch.object(automatic, "eligible_proof", return_value=None):
            self.assertEqual(automatic.finalize(self.linux), "wacht-op-v2-herstelbewijs")
        self.linux.secret_json.assert_not_called()
        self.linux.guard.assert_not_called()
        self.mock_live.assert_not_called()
        self.assertEqual(self.lock, ["locked", "released"])

    def test_completed_release_is_idempotent(self):
        self.state["status"] = "complete"
        self.assertEqual(automatic.finalize(self.linux), "al-afgerond")
        self.linux.secret_json.assert_not_called()

    def test_observed_lock_contention_does_not_write(self):
        @contextmanager
        def contention():
            raise FileExistsError("lock")
            yield

        self.linux.global_lock.side_effect = contention
        self.assertEqual(automatic.finalize(self.linux), "productielock-bezet")
        self.linux.secret_json.assert_not_called()

    def test_partial_first_delete_leaves_persistent_guard(self):
        def apply(plan, *, command, **kwargs):
            command([])
            self.fail("delete had moeten falen")

        def first_delete(linux, requested, before_delete):
            before_delete()
            raise RuntimeError("eerste delete deels uitgevoerd")

        self.linux.apply_finalization_plan.side_effect = apply
        with (
            patch.object(automatic, "eligible_proof", return_value=({"proof_created_at": "now"}, "a" * 64)),
            patch.object(automatic, "inventory", return_value=self.inventory),
            patch.object(automatic, "local_builder"),
            patch.object(automatic, "checked_cache_selectors"),
            patch.object(automatic, "planned_cleanup", return_value=self.plan),
            patch.object(automatic, "save_failure_guard") as guard,
            patch.object(automatic, "remove_cache", side_effect=first_delete),
            self.assertRaisesRegex(RuntimeError, "eerste delete"),
        ):
            automatic.finalize(self.linux)
        guard.assert_called_once()
        self.linux.secret_json.assert_not_called()
        self.linux.guard.assert_called_once_with()
        self.assertEqual(self.linux._write_finalization_audit.call_args.args[0], "failed")

    def test_adopted_pending_release_pauses_only_for_matching_bootstrap(self):
        self.state["adopted"] = True
        with patch.object(
            automatic,
            "root_json",
            return_value={"status": "pending-external-tests", "active_release": self.active},
        ):
            self.assertEqual(automatic.finalize(self.linux), "wachtrijbootstrap-verifieert-pending")
        self.linux.secret_json.assert_not_called()
        with (
            patch.object(automatic, "root_json", return_value={"status": "pending-external-tests", "active_release": {}}),
            self.assertRaisesRegex(ValueError, "andere release"),
        ):
            automatic.finalize(self.linux)

    def test_buildkit_requires_exact_filters_and_no_shared_cache(self):
        linux = Mock()
        record = {"ID": "example123", "Reclaimable": True, "Shared": False,
                  "Mutable": False, "UsageCount": 5, "Parents": [], "Type": "regular"}
        with patch.object(automatic, "build_cache", return_value=[record]) as selected:
            automatic.remove_cache(linux, ["docker", "buildx", "prune", "--force", "--filter",
                                           "id=example123", "--filter", "inuse=false"], Mock())
        self.assertEqual(selected.call_args.args[1], ("id=^example123$", 'private=""', 'immutable=""'))
        invocation = linux.run.call_args.args[0]
        self.assertIn("id=^example123$", invocation)
        self.assertIn('private=""', invocation)
        self.assertIn('immutable=""', invocation)
        self.assertNotIn("inuse=false", invocation)
        self.assertIn("--builder", invocation)
        with self.assertRaises(ValueError):
            automatic.remove_cache(linux, ["docker", "buildx", "prune", "--force"], Mock())

    def test_cache_plan_historical_count_mutable_and_retained_ancestry(self):
        def record(identifier, parents=(), **values):
            return {"ID": identifier, "Parents": list(parents), "Size": 12,
                    "UsageCount": 8, "Reclaimable": True, "Shared": False,
                    "Mutable": False, "Type": "regular"} | values
        records = [record("parent123"), record("leaf123", ["parent123"]),
                   record("mutable123", Mutable=True, Type="source.local"),
                   record("keepancestor"), record("shared123", ["keepancestor"], Shared=True),
                   record("active123", Reclaimable=False),
                   record("unknown123", Mutable=True, Type="unknown")]
        plan = automatic.cache_plan(records)
        self.assertEqual([item["id"] for item in plan], ["leaf123", "mutable123", "parent123"])
        self.assertEqual(sum(item["bytes"] for item in plan), 36)

    def test_mutable_cache_uses_exact_mutable_selector_and_rechecks_parents(self):
        record = {"ID": "mutable123", "Parents": [], "Size": 12, "UsageCount": 9,
                  "Reclaimable": True, "Shared": False, "Mutable": True, "Type": "source.local"}
        with patch.object(automatic, "build_cache", return_value=[record]) as selected:
            self.assertEqual(automatic.checked_cache_selectors(self.linux, "mutable123"),
                             ("id=^mutable123$", 'private=""', 'mutable=""'))
            self.assertEqual(selected.call_args.args[1][-1], 'mutable=""')
        child = record | {"ID": "child123", "Parents": ["mutable123"]}
        with patch.object(automatic, "build_cache", side_effect=[[record, child], [record]]):
            automatic.checked_cache_selectors(self.linux, "mutable123", preceding={"child123"})
        with patch.object(automatic, "build_cache", return_value=[record, child]):
            with self.assertRaisesRegex(ValueError, "afhankelijkheid"):
                automatic.checked_cache_selectors(self.linux, "mutable123")
        for change in ({"Reclaimable": False}, {"Shared": True}, {"Type": "unknown"}):
            with patch.object(automatic, "build_cache", return_value=[record | change]):
                with self.assertRaises(ValueError):
                    automatic.checked_cache_selectors(self.linux, "mutable123")

    def test_cache_only_checks_exact_ids_and_preserves_runtime(self):
        self.state["status"] = "complete"
        records = [{"ID": "leaf123", "Type": "source.local", "Size": 12,
                    "Reclaimable": True, "Shared": False, "Mutable": True,
                    "UsageCount": 3, "Parents": []},
                   {"ID": "shared123", "Type": "regular", "Size": 20,
                    "Reclaimable": True, "Shared": True, "Mutable": False,
                    "UsageCount": 2, "Parents": []}]
        with (patch.object(automatic, "local_builder"),
              patch.object(automatic, "docker_runtime", return_value=([], [], [])) as runtime,
              patch.object(automatic, "build_cache", side_effect=[records, records[1:]]),
              patch.object(automatic, "checked_cache_selectors") as check,
              patch.object(automatic, "remove_cache") as remove,
              patch.object(automatic.shutil, "disk_usage", side_effect=[Mock(free=100), Mock(free=112)])):
            self.assertEqual(automatic.cache_only(self.linux),
                             "cache-afgerond|verwijderd=1|vrij_voor=100|vrij_na=112|verschil=12")
        self.assertEqual(check.call_args.args[1], "leaf123")
        self.assertIn("id=leaf123", remove.call_args.args[1])
        self.assertEqual(runtime.call_count, 2)
        self.linux.secret_json.assert_not_called()
        self.assertEqual(self.lock, ["locked", "released"])

    def test_success_with_unknown_candidates_still_retained(self):
        self.linux.apply_finalization_plan.return_value = {"free_bytes_after": 40 * 1024**3}
        with (
            patch.object(automatic, "eligible_proof", return_value=({"proof_created_at": "now"}, "a" * 64)),
            patch.object(automatic, "inventory", return_value=self.inventory),
            patch.object(automatic, "local_builder"),
            patch.object(automatic, "checked_cache_selectors"),
            patch.object(automatic, "planned_cleanup", return_value={**self.plan, "objects": []}),
        ):
            result = automatic.finalize(self.linux)
        self.assertEqual(result, "afgerond|release=active|objecten=0|vrij_bytes=42949672960")
        self.assertEqual(self.linux.secret_json.call_args.args[1]["status"], "complete")
        self.linux.guard.assert_not_called()
        self.assertEqual(self.lock, ["locked", "released"])

    def test_changed_proof_or_active_release_stops_before_recording_failure_guard(self):
        def apply(plan, *, command, **kwargs):
            command([])
            self.fail("delete had moeten falen")

        def delete(linux, requested, before_delete):
            before_delete()
            self.fail("delete had vóór de mutatie moeten stoppen")

        self.linux.apply_finalization_plan.side_effect = apply
        for active_changes in (False, True):
            with self.subTest(active_changes=active_changes):
                self.linux.current_release_identity.side_effect = [
                    self.active, {"release_id": "wijziging"} if active_changes else self.active,
                ]
                with (
                    patch.object(automatic, "eligible_proof",
                                 side_effect=[({"proof_created_at": "now"}, "a" * 64), None]),
                    patch.object(automatic, "inventory", return_value=self.inventory),
                    patch.object(automatic, "local_builder"),
                    patch.object(automatic, "checked_cache_selectors"),
                    patch.object(automatic, "planned_cleanup", return_value=self.plan),
                    patch.object(automatic, "save_failure_guard") as guard,
                    patch.object(automatic, "remove_cache", side_effect=delete),
                    self.assertRaisesRegex(ValueError, "wijzigde voorafgaand aan verwijdering"),
                ):
                    automatic.finalize(self.linux)
                guard.assert_not_called()
        self.linux.guard.assert_not_called()

    def test_release_retention_keeps_both_rollback_generations_and_new_packages(self):
        record = lambda label, byte: {"path": str(self.linux.CONTROL / "production/releases" / label),
                                      "package_digest": byte * 64}
        active = record("actief", "a")
        previous = record("presentatieterugval", "b")
        backup = record("integrale-terugval", "c")
        retired = record("vervallen-release", "d")
        queued = record("in-wachtrij", "e")
        candidate = record("ongepubliceerd", "f")
        all_records = [active, previous, backup, retired, queued, candidate]
        context = {
            "active": active,
            "previous": previous,
            "rollback": backup,
            "releases": all_records[3:-1],
            "sealed_packages": all_records,
            "inbox": [{"digest": item["package_digest"]} for item in all_records],
        }
        with patch.object(automatic, "queue_references", return_value={queued["package_digest"]}):
            automatic.planned_cleanup(self.linux, context, {}, self.inventory, datetime.now(timezone.utc))
        supplied = self.linux.build_finalization_plan.call_args.args[0]
        self.assertEqual(supplied["releases"], [retired])
        self.assertEqual(supplied["sealed_packages"], [retired])
        self.assertEqual(supplied["inbox"], [{"digest": retired["package_digest"]}])

    def test_historical_data_link_does_not_block_other_cleanup(self):
        self.live.stop()
        with tempfile.TemporaryDirectory() as directory:
            self.linux.CONTROL = Path(directory)
            releases = self.linux.CONTROL / "production/releases"
            packages = self.linux.CONTROL / "packages"
            packages.mkdir()
            names = ("active", "previous", "rollback", "historical", "shared", "retired", "legacy-0123456789ab")
            digests = dict(zip(names, ("a", "b", "c", "d", "d", "e", "f"), strict=True))
            paths = {name: releases / name for name in names}
            identities = {}
            for name, path in paths.items():
                (path / "website/app").mkdir(parents=True)
                identities[path] = {"release_id": name, "package_digest": digests[name] * 64, "commits": {}}
                (path / "release.json").write_text(json.dumps({
                    "schema": "meijendel-integral-release-v1", "release_id": name,
                    "gateway_package_sha256": digests[name] * 64,
                }))
            baseline = paths[names[-1]]
            (baseline / "legacy.json").write_text("{}")
            (baseline / "release.json").write_text(json.dumps({
                "schema": "meijendel-integral-release-v1", "release_id": baseline.name,
                "legacy": True, "mode": "production", "files": {"legacy.json": "f" * 64},
            }))
            self.linux.core.sha.return_value = "f" * 64
            shared_data = Path(directory) / "website-data"
            shared_data.mkdir()
            sentinel = shared_data / "outside-release"
            sentinel.write_text("behouden")
            for name in ("active", "previous", "rollback", "historical"):
                (paths[name] / "website/app/data").symlink_to(shared_data)

            def tree_record(path, kind):
                for element in path.rglob("*"):
                    if element.is_symlink():
                        raise ValueError(f"Onveilig object in finalisatieboom: {element}")
                return {"path": str(path), "kind": kind, "bytes": 1, "fingerprint": [1, 2, 3]}

            def read_json(path):
                if path.name == "journal.json":
                    return {"previous": "previous"}
                if path.name == "last_backup.json":
                    return {"package": str(paths["rollback"])}
                return json.loads(path.read_text()) if path.name == "release.json" else {}

            self.linux.core.current.return_value = paths["active"]
            self.linux._same_identity.side_effect = lambda a, b: a["release_id"] == b["release_id"]
            def read_identity(path):
                if path == baseline:
                    raise ValueError("Release mist integrale pakketidentiteit")
                return identities[path]

            self.linux.release_identity.side_effect = read_identity
            self.linux._tree_record.side_effect = tree_record
            self.linux._release_record.side_effect = lambda path: identities[path] | tree_record(path, "release")
            sealed = [
                {"path": str(packages / (letter * 64)), "package_digest": letter * 64}
                for letter in ("d", "e")
            ]
            inbox = [{"digest": item["package_digest"]} for item in sealed]
            with (
                patch.object(automatic, "root_directory"),
                patch.object(automatic, "root_file", side_effect=Path.lstat),
                patch.object(automatic, "root_json", side_effect=read_json),
                patch.object(automatic, "legacy_inbox", return_value=(inbox, [])),
                patch.object(automatic, "queue_references", return_value=set()),
            ):
                for unknown_digest in (False, True):
                    with self.subTest(unknown_digest=unknown_digest):
                        if unknown_digest:
                            (paths["historical"] / "release.json").write_text("{}")
                        context = automatic.live_context(self.linux, {"release": identities[paths["active"]]})
                        context["sealed_packages"] = sealed
                        self.linux.build_finalization_plan.return_value = {"objects": [], "projected_free_bytes": 0}
                        plan = automatic.planned_cleanup(self.linux, context, {}, self.inventory,
                                                         datetime.now(timezone.utc))
                        candidates = self.linux.build_finalization_plan.call_args.args[0]
                        expected_releases = ["shared", "retired"] if unknown_digest else ["retired"]
                        self.assertCountEqual([item["release_id"] for item in candidates["releases"]],
                                              expected_releases)
                        self.assertEqual(candidates["sealed_packages"], [] if unknown_digest else sealed[1:])
                        self.assertEqual(candidates["inbox"], [] if unknown_digest else inbox[1:])
                        self.assertIn(str(paths["historical"] / "website/app/data"), " ".join(plan["retained"]))
                def read_malformed_identity(path):
                    if path == paths["shared"]:
                        raise AttributeError("releasemanifest bevat een lijst")
                    return read_identity(path)

                self.linux.release_identity.side_effect = read_malformed_identity
                context = automatic.live_context(self.linux, {"release": identities[paths["active"]]})
                self.assertEqual([item["release_id"] for item in context["releases"]], ["retired"])
                self.assertIn("ongeldig historisch releasemanifest", " ".join(context["ignored"]))
                self.assertTrue((paths["historical"] / "website/app/data").is_symlink())
                self.assertEqual(sentinel.read_text(), "behouden")
                paths["rollback"].rename(releases / "renamed")
                with self.assertRaises(FileNotFoundError):
                    automatic.live_context(self.linux, {"release": identities[paths["active"]]})

    def test_namespace_mount_keeps_its_target_and_ordinary_bind_roots(self):
        mountinfo = (
            "22 1 8:0 /var/lib/source\\040files /mnt/ordinary rw shared:4 - ext4 /dev/vda rw\n"
            "29 22 0:4 net:[4026532478] /run/docker/netns/live rw - nsfs nsfs rw\n"
            "30 22 0:4 mnt:[4026532479] /var/lib/vwgm-integral/production/releases/retired/mount rw - nsfs nsfs rw\n"
        )
        with patch.object(automatic.Path, "read_text", return_value=mountinfo):
            self.assertEqual(automatic.mount_sources(), [
                "/mnt/ordinary", "/run/docker/netns/live",
                "/var/lib/source files", "/var/lib/vwgm-integral/production/releases/retired/mount",
            ])

    def test_unknown_or_malformed_mounts_still_block_cleanup(self):
        for row in (
            "29 22 0:4 unknown:[42] /mnt/namespace rw - nsfs nsfs rw",
            "29 22 0:4 net:[42] /mnt/namespace rw - tmpfs none rw",
            "29 22 0:4 net:[42] relative-target rw - nsfs nsfs rw",
            "29 22 0:4 / /mnt/namespace rw - nsfs",
        ):
            with self.subTest(row=row), patch.object(automatic.Path, "read_text", return_value=row):
                with self.assertRaisesRegex(ValueError, "Onbekend hostmountschema"):
                    automatic.mount_sources()

    def test_nonexact_or_referenced_build_cache_cannot_reach_mutation(self):
        invocation = ["docker", "buildx", "prune", "--force", "--filter",
                      "id=example123", "--filter", "inuse=false"]
        for record in (
            {"ID": "ander123", "Parents": []},
            {"ID": "example123", "Reclaimable": True, "Shared": True, "Mutable": False, "UsageCount": 0, "Parents": []},
            {"ID": "kindcache", "Parents": ["example123"]},
        ):
            with self.subTest(record=record):
                with patch.object(automatic, "build_cache", return_value=[record]):
                    start = Mock()
                    with self.assertRaises(ValueError):
                        automatic.remove_cache(self.linux, invocation, start)
                    start.assert_not_called()
        self.linux.run.assert_not_called()

    def test_failure_guard_is_written_as_a_private_durable_state(self):
        with tempfile.TemporaryDirectory() as name:
            state_file = Path(name) / "finalization.json"
            state_file.write_text(json.dumps(self.state))
            self.linux.FINALIZATION_STATE = state_file
            automatic.save_failure_guard(self.linux, self.state, self.plan, "b" * 64)
            persistent = json.loads(state_file.read_bytes())
            self.assertEqual(persistent["status"], "failed")
            self.assertEqual(persistent["cleanup_plan"], self.plan)
            self.assertEqual(persistent["proof_sha256"], "b" * 64)
            self.assertEqual(state_file.stat().st_mode & 0o777, 0o600)
            self.assertEqual(list(Path(name).iterdir()), [state_file])

    def test_v2_step_picks_only_published_bounded_receipts(self):
        with tempfile.TemporaryDirectory() as name:
            spool = Path(name)
            self.linux.CHAIN_RECEIPTS = spool
            self.linux.PROOF_VALIDATOR = spool / "validator.py"
            version_one = {"schema": "vwgm-backup-chain-proof-v1"}
            version_two = {
                "schema": "vwgm-backup-chain-proof-v2",
                "chain_date": "2026-11-29",
                "pull_proof": {"backup": {"created_at": "2026-11-29T00:15:00+00:00"}},
            }
            (spool / "2026-11-28--active.json").write_text(json.dumps(version_one))
            (spool / "2026-11-29--active.json").write_text(json.dumps(version_two))
            (spool / ".2026-11-29--active.json.111.abababababababab.tmp").write_text("partial")
            self.linux._proof_module.return_value.parse_json_object.side_effect = json.loads
            self.linux._proof_module.return_value.validate_chain_proof.side_effect = lambda raw, **kwargs: raw
            self.linux._proof_release_identity.return_value = self.active
            self.linux._instant.side_effect = lambda value, name: datetime.fromisoformat(value)
            self.linux.select_current_chain_proof.side_effect = lambda pairs, *, now: pairs[0]
            with patch.object(automatic, "root_directory"), patch.object(automatic, "root_file"):
                proof, digest = automatic.eligible_proof(
                    self.linux, self.active, "2026-11-28T22:15:00+00:00", datetime.now(timezone.utc)
                )
            self.assertEqual(proof, version_two)
            self.assertRegex(digest, r"^[a-f0-9]{64}$")
            self.assertEqual(self.linux._proof_module.return_value.validate_chain_proof.call_count, 1)

    def test_legacy_inbox_without_root_ownership_does_not_block_other_candidates(self):
        self.linux.STATE = Path("/unmanaged-deploy-state")
        with (
            patch.object(automatic.os.path, "lexists", return_value=True),
            patch.object(automatic, "root_directory", side_effect=ValueError("ton:ton")),
        ):
            paths, ignored = automatic.legacy_inbox(self.linux)
        self.assertEqual(paths, [])
        self.assertIn("buiten het rootbeheer", ignored[0])
        self.linux._tree_record.assert_not_called()


if __name__ == "__main__":
    unittest.main()
