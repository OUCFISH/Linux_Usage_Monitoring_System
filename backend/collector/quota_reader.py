from __future__ import annotations

import pwd
import subprocess
from pathlib import Path


CGROUP_USER_SLICE_ROOT = Path("/sys/fs/cgroup/user.slice")
REAL_USER_HOME_PREFIX = "/data/home/"
NON_LOGIN_SHELLS = {"/usr/sbin/nologin", "/bin/false", "/usr/bin/false", "/bin/sync"}


def read_user_quota(username: str) -> dict[str, object]:
    user_info = _get_user_info(username)
    uid = user_info.pw_uid if user_info else None

    slice_candidates = []
    if username:
        slice_candidates.append(f"user-{username}.slice")
    if uid is not None:
        slice_candidates.append(f"user-{uid}.slice")

    quota = {
        "username": username,
        "uid": uid,
        "cpu_limit_type": "unlimited",
        "cpu_limit_value": None,
        "memory_limit_bytes": None,
        "pids_limit": None,
        "source_type": "system_default",
        "is_enforced": False,
    }

    for slice_name in slice_candidates:
        quota = _merge_quota(quota, _read_quota_from_slice(slice_name))

    quota["is_enforced"] = any(
        quota[key] is not None for key in ("cpu_limit_value", "memory_limit_bytes", "pids_limit")
    )
    return quota


def list_quota_usernames() -> list[str]:
    usernames: set[str] = set()
    if not CGROUP_USER_SLICE_ROOT.exists():
        return []

    for slice_dir in CGROUP_USER_SLICE_ROOT.glob("user-*.slice"):
        name = slice_dir.name
        if name.startswith("user-") and name.endswith(".slice"):
            token = name[len("user-") : -len(".slice")]
            if token.isdigit():
                try:
                    usernames.add(pwd.getpwuid(int(token)).pw_name)
                except KeyError:
                    continue
            elif token:
                usernames.add(token)

    return sorted(usernames)


def list_real_usernames() -> list[str]:
    usernames: list[str] = []
    for user in pwd.getpwall():
        if _is_real_user(user):
            usernames.append(user.pw_name)
    return sorted(usernames)


def _get_user_info(username: str):
    try:
        return pwd.getpwnam(username)
    except KeyError:
        return None


def _is_real_user(user: pwd.struct_passwd) -> bool:
    if user.pw_uid < 1000:
        return False
    if user.pw_shell in NON_LOGIN_SHELLS:
        return False
    return user.pw_dir.startswith(REAL_USER_HOME_PREFIX)


def _merge_quota(base: dict[str, object], override: dict[str, object]) -> dict[str, object]:
    result = dict(base)
    for key in ("cpu_limit_type", "cpu_limit_value", "memory_limit_bytes", "pids_limit", "source_type"):
        value = override.get(key)
        if value is not None and value != "unlimited":
            result[key] = value

    if result["cpu_limit_value"] is None and override.get("cpu_limit_value") is None:
        result["cpu_limit_type"] = "unlimited"

    if override.get("is_enforced"):
        result["is_enforced"] = True
    return result


def _read_quota_from_slice(slice_name: str) -> dict[str, object]:
    quota = {
        "cpu_limit_type": "unlimited",
        "cpu_limit_value": None,
        "memory_limit_bytes": None,
        "pids_limit": None,
        "source_type": None,
        "is_enforced": False,
    }
    slice_path = CGROUP_USER_SLICE_ROOT / slice_name
    if not slice_path.exists():
        return quota

    systemd_quota = _read_quota_from_systemd(slice_name)
    quota = _merge_quota(quota, systemd_quota)

    memory_limit = _read_cgroup_limit(slice_path / "memory.max")
    if memory_limit is not None:
        quota["memory_limit_bytes"] = memory_limit
        quota["source_type"] = quota["source_type"] or "systemd_slice"

    pids_limit = _read_cgroup_limit(slice_path / "pids.max")
    if pids_limit is not None:
        quota["pids_limit"] = pids_limit
        quota["source_type"] = quota["source_type"] or "systemd_slice"

    quota["is_enforced"] = any(
        quota[key] is not None for key in ("cpu_limit_value", "memory_limit_bytes", "pids_limit")
    )
    return quota


def _read_quota_from_systemd(slice_name: str) -> dict[str, object]:
    try:
        result = subprocess.run(
            [
                "systemctl",
                "show",
                slice_name,
                "-p",
                "CPUQuotaPerSecUSec",
                "-p",
                "MemoryMax",
            ],
            check=False,
            capture_output=True,
            text=True,
        )
    except OSError:
        return {
            "cpu_limit_type": "unlimited",
            "cpu_limit_value": None,
            "memory_limit_bytes": None,
            "pids_limit": None,
            "source_type": None,
            "is_enforced": False,
        }

    values: dict[str, str] = {}
    for line in result.stdout.splitlines():
        if "=" in line:
            key, value = line.split("=", 1)
            values[key] = value

    cpu_limit_value = _parse_systemd_cpu_quota(values.get("CPUQuotaPerSecUSec"))
    memory_limit_bytes = _parse_numeric_limit(values.get("MemoryMax"))

    return {
        "cpu_limit_type": "percent" if cpu_limit_value is not None else "unlimited",
        "cpu_limit_value": cpu_limit_value,
        "memory_limit_bytes": memory_limit_bytes,
        "pids_limit": None,
        "source_type": "systemd_slice" if cpu_limit_value is not None or memory_limit_bytes is not None else None,
        "is_enforced": cpu_limit_value is not None or memory_limit_bytes is not None,
    }


def _parse_systemd_cpu_quota(value: str | None) -> float | None:
    if not value or value == "infinity":
        return None
    if value.endswith("ms"):
        return float(value[:-2]) / 10.0
    if value.endswith("s"):
        return float(value[:-1]) * 100.0
    return None


def _read_cgroup_limit(path: Path) -> int | None:
    try:
        raw_value = path.read_text(encoding="utf-8").strip()
    except OSError:
        return None
    return _parse_numeric_limit(raw_value)


def _parse_numeric_limit(value: str | None) -> int | None:
    if not value or value == "max":
        return None
    try:
        return int(value)
    except ValueError:
        return None
