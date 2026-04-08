import os
import socket

import psutil


def collect_host_snapshot() -> dict[str, object]:
    load_1, load_5, load_15 = os.getloadavg()
    memory = psutil.virtual_memory()
    swap = psutil.swap_memory()
    return {
        "host_id": socket.gethostname(),
        "hostname": socket.gethostname(),
        "cpu_percent": psutil.cpu_percent(interval=None),
        "cpu_count": psutil.cpu_count(),
        "load_1": load_1,
        "load_5": load_5,
        "load_15": load_15,
        "memory_total": memory.total,
        "memory_used": memory.used,
        "memory_available": memory.available,
        "memory_percent": memory.percent,
        "swap_total": swap.total,
        "swap_used": swap.used,
        "swap_percent": swap.percent,
        "process_count": len(psutil.pids()),
    }
