import time

from app.core.config import get_settings
from collector.process_metrics import collect_process_snapshots
from collector.system_metrics import collect_host_snapshot
from collector.user_metrics import collect_user_snapshots


def run() -> None:
    settings = get_settings()
    while True:
        processes = collect_process_snapshots()
        host_snapshot = collect_host_snapshot()
        user_snapshots = collect_user_snapshots(processes)
        print(
            {
                "component": "collector",
                "host_snapshot": host_snapshot,
                "user_count": len(user_snapshots),
                "process_count": len(processes),
            }
        )
        time.sleep(settings.collect_interval_seconds)


if __name__ == "__main__":
    run()
