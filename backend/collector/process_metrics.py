from __future__ import annotations

import time
from datetime import datetime, timezone

import psutil


_PROCESS_CPU_CACHE: dict[int, tuple[float, float]] = {}
_SENSITIVE_KEYS = ("password", "passwd", "token", "secret", "apikey", "api_key", "bearer")


def _read_cgroup_path(pid: int) -> str:
    try:
        with open(f"/proc/{pid}/cgroup", "r", encoding="utf-8") as file:
            for line in file:
                parts = line.strip().split(":")
                if len(parts) == 3:
                    return parts[2] or "/"
    except OSError:
        return "/"
    return "/"


def _format_timestamp(epoch_seconds: float) -> str:
    return datetime.fromtimestamp(epoch_seconds, tz=timezone.utc).isoformat()


def _mask_command_part(part: str) -> str:
    lowered = part.lower()
    for key in _SENSITIVE_KEYS:
        if lowered.startswith(f"{key}="):
            return f"{part.split('=', 1)[0]}=***"
        if key in lowered and "=" in part:
            return f"{part.split('=', 1)[0]}=***"
    return part


def mask_command_line(parts: list[str]) -> str:
    return " ".join(_mask_command_part(part) for part in parts)


def _get_process_cpu_percent(proc: psutil.Process, now: float) -> float:
    try:
        cpu_times = proc.cpu_times()
        total_cpu_seconds = float(cpu_times.user + cpu_times.system)
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        return 0.0

    previous = _PROCESS_CPU_CACHE.get(proc.pid)
    _PROCESS_CPU_CACHE[proc.pid] = (now, total_cpu_seconds)
    if previous is None:
        return 0.0

    previous_timestamp, previous_cpu_seconds = previous
    elapsed = now - previous_timestamp
    if elapsed <= 0:
        return 0.0

    cpu_percent = ((total_cpu_seconds - previous_cpu_seconds) / elapsed) * 100
    return round(max(cpu_percent, 0.0), 2)


def collect_process_snapshots(
    username: str | None = None,
    keyword: str | None = None,
    min_runtime_seconds: int | None = None,
) -> list[dict[str, object]]:
    now = time.time()
    keyword_lower = keyword.lower() if keyword else None
    processes: list[dict[str, object]] = []

    for proc in psutil.process_iter(["pid", "ppid", "name", "status", "username", "create_time", "cmdline"]):
        try:
            info = proc.info
            proc_username = info.get("username") or "unknown"
            if username and proc_username != username:
                continue

            runtime_seconds = max(int(now - float(info.get("create_time") or now)), 0)
            if min_runtime_seconds is not None and runtime_seconds < min_runtime_seconds:
                continue

            cmdline = info.get("cmdline") or []
            command_line = mask_command_line(cmdline) if cmdline else str(info.get("name") or "")
            if keyword_lower and keyword_lower not in command_line.lower():
                continue

            uid = None
            try:
                uid = int(proc.uids().real)
            except (psutil.NoSuchProcess, psutil.AccessDenied, AttributeError):
                uid = None

            memory_bytes = int(proc.memory_info().rss)
            processes.append(
                {
                    "username": proc_username,
                    "uid": uid,
                    "pid": int(info["pid"]),
                    "ppid": int(info.get("ppid") or 0),
                    "status": str(info.get("status") or "unknown"),
                    "cpu_percent": _get_process_cpu_percent(proc, now),
                    "memory_bytes": memory_bytes,
                    "started_at": _format_timestamp(float(info.get("create_time") or now)),
                    "runtime_seconds": runtime_seconds,
                    "command_name": str(info.get("name") or ""),
                    "command_line": command_line,
                    "cgroup_path": _read_cgroup_path(int(info["pid"])),
                }
            )
        except (psutil.NoSuchProcess, psutil.AccessDenied, ProcessLookupError):
            continue

    return processes

