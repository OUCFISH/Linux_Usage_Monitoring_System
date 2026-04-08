from fastapi import APIRouter, Query

from app.schemas.process import ProcessListItem, ProcessListResponse
from app.services.monitoring_runtime import runtime


router = APIRouter()


@router.get("", response_model=ProcessListResponse)
def list_processes(
    username: str | None = None,
    keyword: str | None = None,
    sort_by: str = Query(default="cpu_percent"),
    min_runtime_seconds: int | None = Query(default=None, ge=0),
) -> ProcessListResponse:
    snapshot = runtime.get_latest()
    processes = snapshot["processes"]
    if username:
        processes = [item for item in processes if item["username"] == username]
    if keyword:
        processes = [item for item in processes if keyword.lower() in str(item["command_line"]).lower()]
    if min_runtime_seconds is not None:
        processes = [item for item in processes if int(item["runtime_seconds"]) >= min_runtime_seconds]

    allowed_sort_keys = {"cpu_percent", "memory_bytes", "runtime_seconds", "pid", "username"}
    sort_field = sort_by if sort_by in allowed_sort_keys else "cpu_percent"
    processes = sorted(processes, key=lambda item: item.get(sort_field) or 0, reverse=sort_field != "username")

    return ProcessListResponse(
        items=[
            ProcessListItem(
                username=str(item["username"]),
                pid=int(item["pid"]),
                ppid=int(item["ppid"]),
                status=str(item["status"]),
                cpu_percent=float(item["cpu_percent"]),
                memory_bytes=int(item["memory_bytes"]),
                started_at=str(item["started_at"]),
                runtime_seconds=int(item["runtime_seconds"]),
                command_name=str(item["command_name"]),
                command_line=str(item["command_line"]),
                cgroup_path=str(item["cgroup_path"]),
            )
            for item in processes
        ],
        filters={
            "username": username or "",
            "keyword": keyword or "",
            "sort_by": sort_by,
            "min_runtime_seconds": min_runtime_seconds,
        },
    )
