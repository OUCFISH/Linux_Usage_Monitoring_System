from collections import defaultdict

from collector.process_metrics import collect_process_snapshots


def collect_user_snapshots(processes: list[dict[str, object]] | None = None) -> list[dict[str, object]]:
    process_items = processes if processes is not None else collect_process_snapshots()
    users: dict[str, dict[str, object]] = defaultdict(
        lambda: {
            "username": "unknown",
            "uid": None,
            "cpu_percent": 0.0,
            "memory_bytes": 0,
            "process_count": 0,
            "active_process_count": 0,
            "active_command_count": 0,
            "alert_status": "normal",
        }
    )
    user_commands: dict[str, set[str]] = defaultdict(set)

    for proc in process_items:
        username = str(proc.get("username") or "unknown")
        users[username]["username"] = username
        users[username]["uid"] = proc.get("uid")
        users[username]["cpu_percent"] += float(proc.get("cpu_percent") or 0.0)
        users[username]["memory_bytes"] += int(proc.get("memory_bytes") or 0)
        users[username]["process_count"] += 1
        users[username]["active_process_count"] += int(proc.get("status") not in {"zombie", "dead"})
        command_name = str(proc.get("command_name") or "")
        if command_name:
            user_commands[username].add(command_name)

    results: list[dict[str, object]] = []
    for username, item in users.items():
        item["cpu_percent"] = round(float(item["cpu_percent"]), 2)
        item["active_command_count"] = len(user_commands[username])
        if float(item["cpu_percent"]) >= 400 or int(item["process_count"]) >= 200:
            item["alert_status"] = "warning"
        results.append(item)

    return results
