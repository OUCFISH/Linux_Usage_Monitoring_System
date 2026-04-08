import time

from alert_engine.rules import evaluate_alerts
from app.core.config import get_settings
from app.services.monitoring_runtime import runtime


def run() -> None:
    settings = get_settings()
    runtime.start(settings.collect_interval_seconds)
    while True:
        alerts = evaluate_alerts()
        print({"component": "alert_engine", "alert_count": len(alerts)})
        time.sleep(settings.alert_evaluate_interval_seconds)


if __name__ == "__main__":
    run()
