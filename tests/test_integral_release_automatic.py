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
        self.linux.build_finalization_plan.return_value = {}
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
                  "Mutable": False, "UsageCount": 0, "Parents": []}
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
            "releases": all_records[:-1],
            "sealed_packages": all_records,
            "inbox": [{"digest": item["package_digest"]} for item in all_records],
        }
        with (
            patch.object(automatic, "root_json", return_value={"package": backup["path"]}),
            patch.object(automatic, "queue_references", return_value={queued["package_digest"]}),
        ):
            automatic.planned_cleanup(self.linux, context, {}, self.inventory, datetime.now(timezone.utc))
        supplied = self.linux.build_finalization_plan.call_args.args[0]
        self.assertEqual(supplied["releases"], [active, previous, retired])
        self.assertEqual(supplied["sealed_packages"], [retired])
        self.assertEqual(supplied["inbox"], [{"digest": retired["package_digest"]}])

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
