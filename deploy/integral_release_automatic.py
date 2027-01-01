#!/usr/bin/python3
"""Autonomous, root-only cleanup of an already active integral release."""

from __future__ import annotations

from contextlib import ExitStack, contextmanager
from datetime import datetime, timezone
from decimal import Decimal
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import signal
import stat
import subprocess
import sys
import tempfile

POLICY = Path("/etc/vwgm/vps-queue-policy.json")
DOCKER = ("/usr/bin/docker", "--context", "default")
BUILDX = (*DOCKER, "buildx")
ROOT_STATE_SCHEMA = "vwgm-release-finalization-state-v1"
PROOF_NAME = r"\d{4}-\d{2}-\d{2}--[A-Za-z0-9][A-Za-z0-9._-]{0,99}\.json"
PROOF_TEMP = rf"\.{PROOF_NAME}\.\d+\.[a-f0-9]{{16}}\.tmp"
DAY_PROOF_SCHEMA = "vwgm-backup-chain-proof-v2"
RELEASE_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,99}")
HEX_DIGEST = re.compile(r"[a-f0-9]{64}")
CACHE_ID = re.compile(r"[a-z0-9]{6,128}")


def root_directory(path):
    for directory in (*reversed(path.parents), path):
        metadata = directory.lstat()
        if (not stat.S_ISDIR(metadata.st_mode) or metadata.st_uid != 0
                or metadata.st_gid != 0 or metadata.st_mode & 0o022):
            raise ValueError(f"Onveilig beheerd mappad: {directory}")


def root_file(path, *, mode=None):
    metadata = path.lstat()
    if (not stat.S_ISREG(metadata.st_mode) or metadata.st_uid != 0
            or metadata.st_gid != 0 or metadata.st_mode & 0o022
            or (mode is not None and stat.S_IMODE(metadata.st_mode) != mode)):
        raise ValueError(f"Onveilig beheerd bestand: {path}")
    return metadata


def root_json(path):
    root_directory(path.parent)
    root_file(path)
    return json.loads(path.read_bytes())


def load_linux_helper():
    directory = Path(__file__).absolute().parent
    root_directory(directory)
    for name in (Path(__file__).name, "integral_release_linux.py", "integral_release.py"):
        root_file(directory / name)
    spec = importlib.util.spec_from_file_location(
        "integral_release_linux", directory / "integral_release_linux.py"
    )
    if spec is None or spec.loader is None:
        raise RuntimeError("De vaste Linux-releasehelper kan niet worden geladen")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def bootstrap_pending(linux, state, active):
    if state.get("adopted") is not True:
        return False
    policy = root_json(POLICY)
    if policy.get("status") == "active":
        return False
    if policy.get("status") != "pending-external-tests":
        raise ValueError("Onbekende toestand van de wachtrijbootstrap")
    release = policy.get("active_release")
    if not isinstance(release, dict) or not linux._same_identity(release, active):
        raise ValueError("Wachtrijbootstrap verwijst naar een andere release")
    return True


def eligible_proof(linux, active, activated_at, now):
    root_directory(linux.CHAIN_RECEIPTS)
    root_directory(linux.PROOF_VALIDATOR.parent)
    root_file(linux.PROOF_VALIDATOR)
    validator = linux._proof_module()
    matches = []
    for path in sorted(linux.CHAIN_RECEIPTS.iterdir()):
        if re.fullmatch(PROOF_TEMP, path.name):
            continue
        if not re.fullmatch(PROOF_NAME, path.name):
            raise ValueError("Onbekend object in de ketenbewijsspool")
        root_file(path, mode=0o600)
        payload = path.read_bytes()
        raw = validator.parse_json_object(payload)
        if raw.get("schema") == "vwgm-backup-chain-proof-v1":
            continue
        if raw.get("schema") != DAY_PROOF_SCHEMA:
            raise ValueError("Onbekend schema in de ketenbewijsspool")
        value = validator.validate_chain_proof(
            raw, now=now, supported_versions=linux.SUPPORTED_SNAPSHOT_VERSIONS
        )
        identity = linux._proof_release_identity(value)
        if path.name != f'{value["chain_date"]}--{identity["release_id"]}.json':
            raise ValueError("Bestandsnaam hoort niet bij het opgeslagen ketenbewijs")
        if not linux._same_identity(identity, active):
            continue
        backup = linux._instant(value["pull_proof"]["backup"]["created_at"], "back-up")
        if backup > linux._instant(activated_at, "activering"):
            matches.append((value, hashlib.sha256(payload).hexdigest()))
    if not matches:
        return None
    try:
        return linux.select_current_chain_proof(matches, now=now)
    except ValueError as error:
        if str(error) != "Geen actueel en nog beschermd ketenbewijs":
            raise
        return None


def cache_bytes(size):
    # Buildx exposes decimal human-readable sizes in JSON. Use them only for
    # plan estimates; the actual filesystem free space is measured afterward.
    match = re.fullmatch(r"(\d+(?:\.\d+)?)\s*(B|kB|KB|MB|GB|TB|PB)", str(size))
    if match:
        unit = match[2].upper()
        return int(Decimal(match[1]) * 1000 ** ("B", "KB", "MB", "GB", "TB", "PB").index(unit))
    if type(size) is int and size >= 0:
        return size
    raise ValueError("Onbekende eenheid in de BuildKit-cacheinventaris")


def local_builder(linux):
    endpoint = linux.run(
        [*DOCKER, "context", "inspect", "default", "--format", "{{ .Endpoints.docker.Host }}"],
        capture_output=True, text=True,
    ).stdout.strip()
    builder = linux.run([*BUILDX, "inspect", "default"], capture_output=True, text=True).stdout
    drivers = re.findall(r"^Driver:[ \t]*(\S+)[ \t]*$", builder, re.MULTILINE)
    endpoints = re.findall(r"^[ \t]*Endpoint:[ \t]*(\S+)[ \t]*$", builder, re.MULTILINE)
    if (endpoint not in {"unix:///var/run/docker.sock", "unix:///run/docker.sock"}
            or drivers != ["docker"] or len(endpoints) != 1 or endpoints[0] not in {"default", endpoint}):
        raise ValueError("De lokale BuildKit-builder is niet eenduidig bewezen")


def build_cache(linux, selectors=()):
    command = [*BUILDX, "du", "--builder", "default", "--format", "json"]
    for selector in selectors:
        command.extend(("--filter", selector))
    output = linux.run(command, capture_output=True, text=True).stdout
    records = []
    for line in output.splitlines():
        if not line.strip():
            continue
        item = json.loads(line)
        if item.get("Parents") is None:
            item["Parents"] = []
        item["Size"] = cache_bytes(item["Size"])
        if (set(item) != {"ID", "Reclaimable", "Mutable", "Shared", "Size", "UsageCount",
                          "Parents", "CreatedAt", "LastUsedAt", "Description", "Type"}
                or any(type(item[key]) is not bool for key in ("Reclaimable", "Mutable", "Shared"))
                or type(item["UsageCount"]) is not int or item["UsageCount"] < 0
                or not CACHE_ID.fullmatch(str(item.get("ID", "")))
                or not isinstance(item["Parents"], list)
                or any(not CACHE_ID.fullmatch(str(parent)) for parent in item["Parents"])):
            raise ValueError("Onbekend BuildKit-cache-ID of afhankelijkheid")
        records.append(item)
    if len({item["ID"] for item in records}) != len(records):
        raise ValueError("Dubbel BuildKit-cache-ID")
    return records


def mount_sources():
    # The mount point always protects its target. A regular filesystem root
    # can also identify a bind source mounted somewhere else.
    paths = []
    for number, line in enumerate(Path("/proc/self/mountinfo").read_text().splitlines(), 1):
        head, separator, tail = line.partition(" - ")
        fields, filesystem = head.split(), tail.split()
        if not separator or len(fields) < 6 or len(filesystem) != 3 or not fields[4].startswith("/"):
            raise ValueError(f"Onbekend hostmountschema op regel {number}")
        root, target = fields[3:5]
        absolute_paths = [target]
        if root.startswith("/"):
            absolute_paths.append(root)
        elif filesystem[0] != "nsfs" or not re.fullmatch(
                r"(?:cgroup|ipc|mnt|net|pid|pid_for_children|time|time_for_children|user|uts):\[[0-9]+\]", root):
            raise ValueError(f"Onbekend hostmountschema op regel {number} ({filesystem[0]})")
        paths.extend(re.sub(r"\\([0-7]{3})", lambda value: chr(int(value[1], 8)), path)
                     for path in absolute_paths)
    return sorted(set(paths))


def inventory(linux, *, include_cache=True):
    containers = []
    for identifier in linux.run([*DOCKER, "ps", "-aq", "--no-trunc"],
                                capture_output=True, text=True).stdout.split():
        record, = json.loads(linux.run([*DOCKER, "inspect", identifier],
                                       capture_output=True, text=True).stdout)
        if record.get("Id") != identifier:
            raise ValueError("Containerinventaris wijzigde bij uitlezen")
        containers.append({"name": record["Name"].lstrip("/"), "image": record["Image"],
                           "mount_sources": [mount["Source"] for mount in record["Mounts"]
                                             if mount.get("Source")]})
    return {"containers": containers, "host_mount_sources": mount_sources(),
            "build_cache": build_cache(linux) if include_cache else []}


def legacy_inbox(linux):
    inbox = linux.STATE / "integral-inbox"
    if not os.path.lexists(inbox):
        return [], []
    try:
        root_directory(inbox)
    except ValueError:
        # The old inbox is deliberately not a managed write area. Do not
        # traverse an inbox that a former uploader can still modify.
        return [], ["klassieke integrale inbox valt buiten het rootbeheer"]
    records = []
    ignored = []
    for path in sorted(inbox.iterdir()):
        if not re.fullmatch(r"[a-f0-9]{40}\.tar\.gz", path.name):
            ignored.append(f"onbekend inboxobject: {path.name}")
            continue
        try:
            root_file(path)
        except ValueError:
            ignored.append(f"inboxobject zonder veilig root-eigendom: {path.name}")
            continue
        item = linux._tree_record(path, "inbox_archive")
        records.append(dict(item, digest=linux.core.sha(path)))
    return records, ignored


def rollback_release_path(linux, releases):
    backup = root_json(linux.CONTROL / "production/last_backup.json")
    package = Path(backup.get("package") or "")
    if package.parent != releases or not RELEASE_NAME.fullmatch(package.name):
        raise ValueError("De rollbackrelease uit last_backup.json is niet aantoonbaar begrensd")
    return package


def release_identity(linux, path):
    root_directory(path)
    root_file(path / "release.json")
    identity = linux.release_identity(path)
    if identity["release_id"] != path.name:
        raise ValueError(f"Release-ID wijkt af van het beheerde pad: {path}")
    return dict(identity, path=str(path))


def retained_release_digests(linux, path):
    # This metadata can protect a package, never make it eligible for deletion.
    try:
        manifest = root_json(path / "release.json")
        if (isinstance(manifest, dict) and manifest.get("schema") == "meijendel-integral-release-v1"
                and manifest.get("release_id") == path.name):
            digest = manifest.get("gateway_package_sha256")
            if isinstance(digest, str) and HEX_DIGEST.fullmatch(digest):
                return {digest}
            if ("gateway_package_sha256" not in manifest and manifest.get("legacy") is True
                    and manifest.get("mode") == "production" and re.fullmatch(r"legacy-[a-f0-9]{12}", path.name)):
                baseline = path / "legacy.json"
                root_file(baseline)
                if manifest.get("files") == {baseline.name: linux.core.sha(baseline)}:
                    return set()
    except (ValueError, FileNotFoundError):
        pass
    return {None}


def live_context(linux, state):
    root = linux.CONTROL / "production"
    releases = root / "releases"
    packages = linux.CONTROL / "packages"
    for directory in (releases, packages):
        root_directory(directory)
    active_path = linux.core.current(root)
    if active_path is None or active_path.parent != releases:
        raise ValueError("Geen veilige actieve release")
    journal = root_json(root / "journal.json")
    if not journal.get("activated_at") and state.get("adopted") is True:
        journal = dict(journal, activated_at=state["activated_at"])
    previous_name = journal.get("previous")
    if not isinstance(previous_name, str) or not RELEASE_NAME.fullmatch(previous_name):
        raise ValueError("Productiejournal mist de directe voorganger")
    previous_path = releases / previous_name
    if active_path == previous_path:
        raise ValueError("Geen eenduidige vorige release")

    rollback_path = rollback_release_path(linux, releases)
    protected = {
        path: release_identity(linux, path) for path in dict.fromkeys((active_path, previous_path, rollback_path))
    }
    active = protected[active_path]
    if not linux._same_identity(active, state["release"]):
        raise ValueError("Finalisatiestatus hoort niet bij de gevonden actieve release")
    for name, commit in active["commits"].items():
        path = linux.STATE / f"{name}.commit"
        root_file(path)
        if path.read_text().strip() != commit:
            raise ValueError(f"Actueel VPS-statebestand wijkt af: {name}")
    linux.LinuxHooks(root_json(root / "private/settings.json")).health(active_path)
    if linux.core.current(root) != active_path:
        raise ValueError("Actieve release wijzigde tijdens de rooktest")

    records, ignored, retained_digests = [], [], set()
    for path in sorted(releases.iterdir()):
        if path in protected:
            continue
        try:
            if not RELEASE_NAME.fullmatch(path.name):
                raise ValueError("onbekende releasenaam")
            record = linux._tree_record(path, "release")
            try:
                identity = release_identity(linux, path)
            except (AttributeError, KeyError, TypeError) as error:
                raise ValueError("ongeldig historisch releasemanifest") from error
            records.append(record | identity)
        except (ValueError, FileNotFoundError) as error:
            ignored.append(f"historische release behouden: {path} ({error})")
            retained_digests.update(retained_release_digests(linux, path))

    sealed, staging = [], []
    for path in sorted(packages.iterdir()):
        if re.fullmatch(r"\.receive-[a-z0-9_]{8}", path.name):
            staging.append(linux._tree_record(path, "staging"))
        elif HEX_DIGEST.fullmatch(path.name):
            sealed.append(linux._sealed_record(path))
        else:
            raise ValueError("Onbekend object in beheerde pakketopslag")
    inbox, ignored_inbox = legacy_inbox(linux)
    return {
        "active": active, "previous": protected[previous_path], "rollback": protected[rollback_path],
        "journal": journal, "health": root_json(root / "health.json"), "releases": records,
        "sealed_packages": sealed, "staging": staging, "inbox": inbox,
        "ignored": ignored + ignored_inbox, "retained_release_digests": retained_digests,
        "free_bytes": shutil.disk_usage(linux.CONTROL).free,
    }


def queue_references(linux, now):
    protected = set()
    active = linux.QUEUE_CONFIG / "active.json"
    record = linux.QUEUE_CONFIG / "receipt.json"
    for path in (active, record):
        if not os.path.lexists(path):
            continue
        data = root_json(path)
        approval = data if path == active else data["approval"]
        if type(approval["expires_at"]) is not int:
            raise ValueError("Wachtrijbewijs mist een geldige verlooptijd")
        if approval["expires_at"] <= now.timestamp():
            continue
        if path == active:
            steps = [data]
        else:
            steps = data["plan"]["steps"]
        for step in steps:
            if step["operation"] == "meijendel-deploy":
                if not HEX_DIGEST.fullmatch(step["identity"]):
                    raise ValueError("Wachtrijverwijzing heeft geen exacte pakketdigest")
                protected.add(step["identity"])
    return protected


def planned_cleanup(linux, context, proof, observed, now):
    retained_digests = context.get("retained_release_digests", set())
    protected = queue_references(linux, now) | (retained_digests - {None}) | {
        context[name]["package_digest"] for name in ("active", "previous", "rollback")
    }
    # Only packages with a release history here demonstrably belong to this
    # retention policy. Keep the package stores if that inventory is incomplete.
    historical = {release["package_digest"] for release in context["releases"]} - protected
    deletable_digests = historical if None not in retained_digests else set()
    scoped = dict(
        context,
        releases=[item for item in context["releases"] if item["package_digest"] not in protected],
        sealed_packages=[item for item in context["sealed_packages"] if item["package_digest"] in deletable_digests],
        inbox=[item for item in context["inbox"] if item["digest"] in deletable_digests],
    )
    # The deployed Linux helper still requires UsageCount == 0. Keep its
    # release/path checks and supply our independently checked cache plan.
    plan = linux.build_finalization_plan(scoped, proof, dict(observed, build_cache=[]))
    caches = cache_plan(observed["build_cache"])
    plan["objects"].extend(caches)
    plan["projected_free_bytes"] += sum(item["bytes"] for item in caches)
    retained = [item["path"] for item in context["sealed_packages"]
                if item["package_digest"] not in historical and item["package_digest"] not in protected]
    plan["retained"] = context.get("ignored", []) + [
        f"verzegeld pakket zonder lokale uitrolhistorie: {path}" for path in retained
    ]
    if None in retained_digests:
        plan["retained"].append("verzegelde pakketten en inboxarchieven behouden: historische identiteit onbekend")
    return plan


def path_candidate(linux, item):
    roots = {
        "release": (linux.CONTROL / "production/releases", r"[A-Za-z0-9][A-Za-z0-9._-]{0,99}"),
        "sealed_package": (linux.CONTROL / "packages", HEX_DIGEST),
        "staging": (linux.CONTROL / "packages", r"\.receive-[a-z0-9_]{8}"),
        "inbox_archive": (linux.STATE / "integral-inbox", r"[a-f0-9]{40}\.tar\.gz"),
    }
    path = Path(item["path"])
    parent, name = roots[item["kind"]]
    if path.parent != parent or not re.fullmatch(name, path.name):
        raise ValueError(f"Onbekend verwijderpad: {path}")
    root_directory(parent)
    return path


def remove_path(linux, item, before_delete):
    path = path_candidate(linux, item)
    observed = inventory(linux, include_cache=False)
    mountpaths = [Path(source) for source in observed["host_mount_sources"]]
    for container in observed["containers"]:
        for source in map(Path, container["mount_sources"]):
            if path.is_relative_to(source) or source.is_relative_to(path):
                raise ValueError(f"Verwijderobject heeft een containermount: {path}")
    if any(source.is_relative_to(path) for source in mountpaths):
        raise ValueError(f"Verwijderobject heeft een hostmount: {path}")
    with context_fd(path.parent) as parent_fd:
        info = os.stat(path.name, dir_fd=parent_fd, follow_symlinks=False)
        expected = [info.st_dev, info.st_ino, info.st_ctime_ns]
        intended_type = stat.S_ISREG if item["kind"] == "inbox_archive" else stat.S_ISDIR
        if (expected != item["fingerprint"] or not intended_type(info.st_mode)
                or info.st_uid != 0 or info.st_gid != 0 or info.st_mode & 0o022):
            raise ValueError(f"Verwijderobject veranderde sinds het plan: {path}")
        if intended_type is stat.S_ISDIR:
            if not shutil.rmtree.avoids_symlink_attacks:
                raise RuntimeError("Veilige directorydescriptor-verwijdering ontbreekt")
            for nested in path.rglob("*"):
                metadata = nested.lstat()
                if (metadata.st_dev != info.st_dev or metadata.st_uid != 0 or metadata.st_gid != 0
                        or metadata.st_mode & 0o022
                        or not (stat.S_ISDIR(metadata.st_mode) or stat.S_ISREG(metadata.st_mode))):
                    raise ValueError(f"Verwijdermap bevat een onverwacht object: {nested}")
        before_delete()
        if intended_type is stat.S_ISDIR:
            shutil.rmtree(path.name, dir_fd=parent_fd)
        else:
            os.unlink(path.name, dir_fd=parent_fd)


@contextmanager
def context_fd(directory):
    fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        yield fd
    finally:
        os.close(fd)


# BuildKit stores disposable build data in these record types. Retain
# frontend/internal and unknown types, and all image-shared records.
DISPOSABLE_CACHE_TYPES = {"regular", "source.local", "source.git.checkout", "exec.cachemount"}


def cache_disposable(record):
    return (record["Reclaimable"] is True and record["Shared"] is False
            and record["Type"] in DISPOSABLE_CACHE_TYPES)


def cache_plan(records):
    # UsageCount is a historical counter. Reclaimable reports current use.
    # Plan leaves first; a retained child also retains its entire ancestry.
    remaining = {item["ID"]: item for item in records}
    plan = []
    while True:
        referenced = {parent for item in remaining.values() for parent in item["Parents"]}
        leaves = [item for item in remaining.values()
                  if item["ID"] not in referenced and cache_disposable(item)]
        if not leaves:
            return plan
        for item in leaves:
            plan.append({"kind": "buildkit_cache", "id": item["ID"],
                         "reason": "reclaimable, private, disposable build cache; children first",
                         "bytes": item["Size"]})
            del remaining[item["ID"]]


def checked_cache_selectors(linux, identifier, *, preceding=()):
    if not CACHE_ID.fullmatch(identifier):
        raise ValueError("BuildKit-verwijderopdracht mist één exact cache-ID")
    seen = build_cache(linux)
    matches = [item for item in seen if item["ID"] == identifier]
    if len(matches) != 1 or not cache_disposable(matches[0]):
        raise ValueError("BuildKit-cache is niet aantoonbaar vrij en privé")
    if any(identifier in item["Parents"] and item["ID"] not in preceding for item in seen):
        raise ValueError("BuildKit-cache heeft nog een afhankelijkheid")
    # Buildx translates id= to a regex. Presence flags have empty values.
    flag = 'mutable=""' if matches[0]["Mutable"] else 'immutable=""'
    selectors = (f"id=^{identifier}$", 'private=""', flag)
    selected = build_cache(linux, selectors)
    if len(selected) != 1 or selected[0]["ID"] != identifier:
        raise ValueError("BuildKit-selectors leverden niet exact het geplande cache-ID")
    record = selected[0]
    if not cache_disposable(record) or record["Mutable"] != matches[0]["Mutable"]:
        raise ValueError("BuildKit-cache is inmiddels gewijzigd of in gebruik")
    return selectors


def remove_cache(linux, requested, before_delete):
    # Accept only the existing plan executor's one-ID request and let the
    # new bounded selector, rather than the old command, reach Docker.
    prefix = ["docker", "buildx", "prune", "--force", "--filter"]
    if (requested[:5] != prefix or len(requested) != 8
            or requested[6:] != ["--filter", "inuse=false"]
            or not requested[5].startswith("id=")):
        raise ValueError("BuildKit-verwijderopdracht mist één exact cache-ID")
    selectors = checked_cache_selectors(linux, requested[5][3:])
    command = [*BUILDX, "prune", "--builder", "default", "--force"]
    for selector in selectors:
        command.extend(("--filter", selector))
    before_delete()
    linux.run(command)


def save_failure_guard(linux, state, plan, proof_digest):
    # Persist the exact plan and the guard before the very first removal.
    # A reboot or failure inside that removal must also stop the next attempt.
    path = linux.FINALIZATION_STATE
    payload = dict(state, status="failed", failed_at=datetime.now(timezone.utc).isoformat(),
                   cleanup_in_progress=True, proof_sha256=proof_digest, cleanup_plan=plan)
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, prefix=".cleanup-state-", delete=False) as stream:
        temporary = Path(stream.name)
        try:
            json.dump(payload, stream)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
            os.replace(temporary, path)
            with context_fd(path.parent) as parent_fd:
                os.fsync(parent_fd)
        finally:
            temporary.unlink(missing_ok=True)


def finalize(linux):
    with ExitStack() as stack:
        try:
            start_mutation = stack.enter_context(linux.global_lock())
        except FileExistsError:
            return "productielock-bezet"
        linux.secure_file(linux.FINALIZATION_STATE)
        state = linux.jsonfile(linux.FINALIZATION_STATE)
        if state.get("schema") != ROOT_STATE_SCHEMA:
            raise ValueError("Onbekend schema van de finalisatiestatus")
        if state.get("status") == "complete":
            return "al-afgerond"
        if state.get("status") != "pending":
            raise ValueError("Finalisatiestatus vereist herstelcontrole")
        active = linux.current_release_identity()
        activated_at = state["activated_at"]
        adopted = linux.require_pending_finalization(state, active, activated_at)
        if bootstrap_pending(linux, state, active):
            return "wachtrijbootstrap-verifieert-pending"
        now = datetime.now(timezone.utc)
        matching = eligible_proof(linux, active, activated_at, now)
        if matching is None:
            return "wacht-op-v2-herstelbewijs"
        for name in ("VWG_M.rollback.pending", "Meijendel.rollback.pending"):
            if os.path.lexists(linux.STATE / name):
                raise ValueError(f"Er staat een open rollbackactie: {name}")

        proof, proof_digest = matching
        context = live_context(linux, state)
        if not linux._same_identity(context["active"], active):
            raise ValueError("Actieve release wijzigde tijdens de voorbereidingscontrole")
        linux.require_pending_finalization(state, active, context["journal"]["activated_at"])
        local_builder(linux)
        plan = planned_cleanup(linux, context, proof, inventory(linux), now) | {"proof_sha256": proof_digest}
        preceding = set()
        for item in plan["objects"]:
            if item["kind"] == "buildkit_cache":
                checked_cache_selectors(linux, item["id"], preceding=preceding)
                preceding.add(item["id"])
            else:
                path_candidate(linux, item)
        linux._write_finalization_audit("planned", active, active["package_digest"],
                                        proof_sha256=proof_digest, plan=plan)

        completed = []
        attempted = False

        def before_delete():
            nonlocal attempted
            if attempted:
                return
            if not linux._same_identity(linux.current_release_identity(), active):
                raise ValueError("Actieve release wijzigde voorafgaand aan verwijdering")
            if linux.jsonfile(linux.FINALIZATION_STATE) != state:
                raise ValueError("Finalisatiestatus wijzigde voorafgaand aan verwijdering")
            fresh = eligible_proof(linux, active, activated_at, datetime.now(timezone.utc))
            if fresh is None or fresh[1] != proof_digest:
                raise ValueError("Herstelbewijs wijzigde voorafgaand aan verwijdering")
            save_failure_guard(linux, state, plan, proof_digest)
            start_mutation()
            attempted = True

        try:
            result = linux.apply_finalization_plan(
                plan, remove_path=lambda item: remove_path(linux, item, before_delete),
                command=lambda command: remove_cache(linux, command, before_delete),
                free_bytes=lambda: shutil.disk_usage(linux.CONTROL).free,
                record_progress=completed.append,
            )
            remaining = inventory(linux)
            linux.verify_finalization_result(
                plan, remaining_paths={item["path"] for item in plan["objects"]
                                       if "path" in item and os.path.lexists(item["path"])},
                remaining_cache_ids={item["ID"] for item in remaining["build_cache"]},
            )
            if not linux._same_identity(linux.current_release_identity(), active):
                raise ValueError("Actieve release wijzigde gedurende de opruiming")
            free_bytes = result["free_bytes_after"]
            audit_fields = dict(proof_sha256=proof_digest, plan=plan, completed=completed,
                                free_bytes_after=free_bytes)
            if free_bytes < linux.MIN_FINALIZED_FREE_BYTES:
                linux._write_finalization_audit("blocked", active, active["package_digest"],
                                                error="Minder dan 36 GiB vrij na geverifieerde opruiming",
                                                **audit_fields)
                linux.secret_json(linux.FINALIZATION_STATE, state)
                start_mutation(False)
                return "ruimte-onder-36-gib"
            audit = linux._write_finalization_audit("complete", active, active["package_digest"], **audit_fields)
            linux.secret_json(linux.FINALIZATION_STATE, dict(
                state, status="complete", adopted=adopted, proof_created_at=proof["proof_created_at"],
                completed_at=audit["recorded_at"],
            ))
            return f"afgerond|release={active['release_id']}|objecten={len(completed)}|vrij_bytes={free_bytes}"
        except Exception as error:
            linux._write_finalization_audit(
                "failed" if attempted else "blocked", active, active["package_digest"],
                proof_sha256=proof_digest, plan=plan, completed=completed,
                error=f"{type(error).__name__}: {error}",
            )
            raise


def docker_runtime(linux):
    containers = inventory(linux, include_cache=False)["containers"]
    images = linux.run([*DOCKER, "image", "ls", "--no-trunc", "--format", "{{.ID}}|{{.Repository}}|{{.Tag}}"],
                       capture_output=True, text=True).stdout.splitlines()
    states = linux.run([*DOCKER, "ps", "-a", "--no-trunc", "--format", "{{.ID}}|{{.Image}}|{{.State}}"],
                       capture_output=True, text=True).stdout.splitlines()
    return sorted(containers, key=lambda item: item["name"]), sorted(images), sorted(states)


def cache_only(linux):
    # Separate owner-approved maintenance of the builder after a completed
    # release. Never reopen finalization or remove a release, rollback or image.
    with linux.global_lock():
        state = linux.jsonfile(linux.FINALIZATION_STATE)
        active = linux.current_release_identity()
        if state.get("status") != "complete" or not linux._same_identity(state["release"], active):
            raise ValueError("Geen afgeronde actuele release voor afzonderlijke cacheopruiming")
        local_builder(linux)
        before = docker_runtime(linux)
        space = shutil.disk_usage(linux.CONTROL).free
        records = build_cache(linux)
        plan = cache_plan(records)
        planned = {item["id"] for item in plan}
        preceding = set()
        for item in plan:
            checked_cache_selectors(linux, item["id"], preceding=preceding)
            preceding.add(item["id"])
        for item in records:
            print("CACHE|" + json.dumps({key: item[key] for key in
                  ("ID", "Type", "Size", "Reclaimable", "Shared", "Mutable", "UsageCount", "Parents")}
                  | {"planned": item["ID"] in planned}), flush=True)
        print(f"CACHEPLAN|records={len(records)}|kandidaten={len(plan)}|bytes={sum(item['bytes'] for item in plan)}|vrij={space}", flush=True)
        remaining = {item["ID"] for item in records}
        try:
            for item in plan:
                identifier = item["id"]
                if identifier not in remaining:
                    raise ValueError("Cache-ID onverwacht verdwenen vóór eigen verwijdering")
                remove_cache(linux, ["docker", "buildx", "prune", "--force", "--filter",
                                      "id=" + identifier, "--filter", "inuse=false"], lambda: None)
                observed = {record["ID"] for record in build_cache(linux)}
                if remaining - observed != {identifier} or observed - remaining:
                    raise ValueError("BuildKit-inventaris wijkt af van de exacte verwijderopdracht")
                remaining = observed
                print(f"CACHE|verwijderd|{identifier}|bytes={item['bytes']}", flush=True)
        finally:
            if before != docker_runtime(linux) or not linux._same_identity(linux.current_release_identity(), active):
                raise ValueError("Actieve release of Docker-inventaris wijzigde tijdens cacheopruiming")
        free = shutil.disk_usage(linux.CONTROL).free
        return f"cache-afgerond|verwijderd={len(plan)}|vrij_voor={space}|vrij_na={free}|verschil={free-space}"


def main():
    if os.geteuid() != 0 or sys.argv[1:] not in ([], ["--cache-only"]):
        print("BLOKKADE|automatische-vps-opruiming|vaste root-opdracht of afzonderlijke cacheopruiming vereist", file=sys.stderr)
        return 2
    os.umask(0o077)

    def interrupt(signum, frame):
        raise RuntimeError(f"Automatische opruiming onderbroken door signaal {signum}")

    for signum in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
        signal.signal(signum, interrupt)
    try:
        linux = load_linux_helper()
        root_directory(linux.STATE)
        root_directory(linux.CONTROL)
        result = cache_only(linux) if sys.argv[1:] else finalize(linux)
    except (OSError, ValueError, RuntimeError, KeyError, TypeError, subprocess.CalledProcessError) as error:
        print(f"BLOKKADE|automatische-vps-opruiming|{error}", file=sys.stderr)
        return 1
    if result == "ruimte-onder-36-gib":
        print(f"AANDACHT|automatische-vps-opruiming|{result}")
    elif result.startswith(("afgerond|", "cache-afgerond|")):
        print(f"GROEN|automatische-vps-opruiming|{result}")
    else:
        print(f"STATUS|automatische-vps-opruiming|{result}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
