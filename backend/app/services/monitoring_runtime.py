from __future__ import annotations

import threading
from collections import defaultdict, deque
from copy import deepcopy
from datetime import datetime, timezone
from typing import Any

from collector.process_metrics import collect_process_snapshots
from collector.quota_reader import read_user_quota
from collector.system_metrics import collect_host_snapshot
from collector.user_metrics import collect_user_snapshots


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _trim_history(points: list[dict[str, Any]], range_value: str) -> list[dict[str, Any]]:
    limits = {
        "1h": 12,
        "6h": 72,
        "24h": 288,
        "7d": 2016,
    }
    return points[-limits[range_value] :]


class MonitoringRuntime:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._thread: threading.Thread | None = None
        self._stop_event = threading.Event()
        self._started = False
        self._interval_seconds = 5
        self._latest: dict[str, Any] = {
            "host": {},
            "users": [],
            "processes": [],
            "updated_at": None,
        }
        self._overview_history: deque[dict[str, Any]] = deque(maxlen=2016)
        self._user_history: dict[str, deque[dict[str, Any]]] = defaultdict(lambda: deque(maxlen=2016))

    def start(self, interval_seconds: int) -> None:
        with self._lock:
            if self._started:
                return
            self._interval_seconds = interval_seconds
            self._stop_event.clear()
            self._thread = threading.Thread(target=self._run, name="monitoring-runtime", daemon=True)
            self._thread.start()
            self._started = True

    def stop(self) -> None:
        with self._lock:
            if not self._started:
                return
            self._stop_event.set()
            self._started = False

    def _run(self) -> None:
        self.collect_once()
        while not self._stop_event.wait(self._interval_seconds):
            self.collect_once()

    def collect_once(self) -> None:
        processes = collect_process_snapshots()
        users = collect_user_snapshots(processes)
        host = collect_host_snapshot()
        host["active_user_count"] = len(users)
        host["alert_count"] = sum(1 for user in users if user.get("alert_status") != "normal")
        timestamp = _utc_now()

        overview_point = {
            "timestamp": timestamp,
            "cpu_percent": host["cpu_percent"],
            "memory_used": host["memory_used"],
            "swap_used": host["swap_used"],
            "load_1": host["load_1"],
        }

        with self._lock:
            self._latest = {
                "host": host,
                "users": users,
                "processes": processes,
                "updated_at": timestamp,
            }
            self._overview_history.append(overview_point)
            for user in users:
                username = str(user["username"])
                self._user_history[username].append(
                    {
                        "timestamp": timestamp,
                        "cpu_percent": user["cpu_percent"],
                        "memory_bytes": user["memory_bytes"],
                        "process_count": user["process_count"],
                    }
                )

    def get_latest(self) -> dict[str, Any]:
        with self._lock:
            latest = deepcopy(self._latest)
        if not latest["host"]:
            self.collect_once()
            with self._lock:
                latest = deepcopy(self._latest)
        return latest

    def get_overview_history(self, range_value: str) -> list[dict[str, Any]]:
        with self._lock:
            points = list(self._overview_history)
        return _trim_history(points, range_value)

    def get_user_history(self, username: str, range_value: str) -> list[dict[str, Any]]:
        with self._lock:
            points = list(self._user_history.get(username, []))
        return _trim_history(points, range_value)

    def get_user_quota(self, username: str) -> dict[str, object]:
        return read_user_quota(username)


runtime = MonitoringRuntime()

