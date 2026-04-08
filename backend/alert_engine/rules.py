from app.services.monitoring_runtime import runtime


def evaluate_alerts() -> list[dict[str, object]]:
    snapshot = runtime.get_latest()
    host = snapshot["host"]
    alerts: list[dict[str, object]] = []

    if host and float(host.get("cpu_percent", 0.0)) >= 90:
        alerts.append({"target_type": "host", "target_key": host["host_id"], "severity": "critical"})
    if host and float(host.get("memory_percent", 0.0)) >= 90:
        alerts.append({"target_type": "host", "target_key": host["host_id"], "severity": "critical"})

    for user in snapshot["users"]:
        if user.get("alert_status") != "normal":
            alerts.append(
                {
                    "target_type": "user",
                    "target_key": user["username"],
                    "severity": "warning",
                }
            )

    return alerts
