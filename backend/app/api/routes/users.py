import grp

from fastapi import APIRouter, HTTPException, Query

from collector.quota_reader import list_real_usernames
from app.schemas.user import (
    UserDetailResponse,
    UserHistoryPoint,
    UserHistoryResponse,
    UserListItem,
    UserListResponse,
    UserProcessItem,
    UserProcessesResponse,
    UserQuotaResponse,
)
from app.services.monitoring_runtime import runtime


router = APIRouter()


@router.get("", response_model=UserListResponse)
def list_users(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    search: str | None = None,
    sort_by: str = Query(default="cpu_percent"),
    alert_only: bool = False,
) -> UserListResponse:
    snapshot = runtime.get_latest()
    users = snapshot["users"]
    real_usernames = set(list_real_usernames())
    users = [item for item in users if str(item["username"]) in real_usernames]

    if search:
        users = [item for item in users if search.lower() in str(item["username"]).lower()]
    if alert_only:
        users = [item for item in users if item.get("alert_status") != "normal"]

    allowed_sort_keys = {
        "cpu_percent",
        "memory_bytes",
        "process_count",
        "active_process_count",
        "active_command_count",
        "username",
    }
    sort_field = sort_by if sort_by in allowed_sort_keys else "cpu_percent"
    users = sorted(users, key=lambda item: item.get(sort_field) or 0, reverse=sort_field != "username")

    total = len(users)
    start = (page - 1) * page_size
    end = start + page_size
    page_items = users[start:end]

    return UserListResponse(
        page=page,
        page_size=page_size,
        total=total,
        items=[
            UserListItem(
                username=str(item["username"]),
                uid=int(item["uid"]) if item.get("uid") is not None else -1,
                cpu_percent=float(item["cpu_percent"]),
                memory_bytes=int(item["memory_bytes"]),
                process_count=int(item["process_count"]),
                active_process_count=int(item["active_process_count"]),
                active_command_count=int(item["active_command_count"]),
                alert_status=str(item["alert_status"]),
            )
            for item in page_items
        ],
        filters={"search": search or "", "sort_by": sort_by, "alert_only": alert_only},
    )


@router.get("/{username}", response_model=UserDetailResponse)
def get_user_detail(username: str) -> UserDetailResponse:
    snapshot = runtime.get_latest()
    user = next((item for item in snapshot["users"] if item["username"] == username), None)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    return UserDetailResponse(
        username=username,
        uid=int(user["uid"]) if user.get("uid") is not None else None,
        groups=_resolve_groups(username),
        cpu_percent=float(user["cpu_percent"]),
        memory_bytes=int(user["memory_bytes"]),
        process_count=int(user["process_count"]),
        active_process_count=int(user["active_process_count"]),
        active_command_count=int(user["active_command_count"]),
        alert_status=str(user["alert_status"]),
        alert_count=0 if user["alert_status"] == "normal" else 1,
    )


@router.get("/{username}/history", response_model=UserHistoryResponse)
def get_user_history(
    username: str,
    range_value: str = Query(default="1h", alias="range", pattern="^(1h|6h|24h|7d)$"),
) -> UserHistoryResponse:
    points = runtime.get_user_history(username, range_value)
    return UserHistoryResponse(
        username=username,
        range=range_value,
        points=[
            UserHistoryPoint(
                timestamp=str(point["timestamp"]),
                cpu_percent=float(point["cpu_percent"]),
                memory_bytes=int(point["memory_bytes"]),
                process_count=int(point["process_count"]),
            )
            for point in points
        ],
    )


@router.get("/{username}/processes", response_model=UserProcessesResponse)
def get_user_processes(username: str) -> UserProcessesResponse:
    snapshot = runtime.get_latest()
    return UserProcessesResponse(
        username=username,
        items=[
            UserProcessItem(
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
            for item in snapshot["processes"]
            if item["username"] == username
        ],
    )


@router.get("/{username}/quota", response_model=UserQuotaResponse)
def get_user_quota(username: str) -> UserQuotaResponse:
    quota = runtime.get_user_quota(username)
    return UserQuotaResponse(
        username=username,
        cpu_limit_type=str(quota["cpu_limit_type"]),
        cpu_limit_value=quota["cpu_limit_value"],
        memory_limit_bytes=quota["memory_limit_bytes"],
        pids_limit=quota["pids_limit"],
        source_type=str(quota["source_type"]),
        is_enforced=bool(quota["is_enforced"]),
    )


def _resolve_groups(username: str) -> list[str]:
    groups: list[str] = []
    for group in grp.getgrall():
        if username in group.gr_mem:
            groups.append(group.gr_name)
    return groups
