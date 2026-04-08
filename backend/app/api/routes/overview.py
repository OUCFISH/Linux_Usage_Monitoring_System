from fastapi import APIRouter, Query

from app.schemas.overview import (
    OverviewHistoryPoint,
    OverviewHistoryResponse,
    OverviewRealtimeResponse,
    TopUserSnapshot,
)
from app.services.monitoring_runtime import runtime


router = APIRouter()


@router.get("/realtime", response_model=OverviewRealtimeResponse)
def get_overview_realtime() -> OverviewRealtimeResponse:
    snapshot = runtime.get_latest()
    host = snapshot["host"]
    users = snapshot["users"]
    return OverviewRealtimeResponse(
        host_id=str(host["host_id"]),
        hostname=str(host["hostname"]),
        cpu_count=int(host["cpu_count"]),
        cpu_percent=float(host["cpu_percent"]),
        memory_total=int(host["memory_total"]),
        memory_used=int(host["memory_used"]),
        memory_available=int(host["memory_available"]),
        memory_percent=float(host["memory_percent"]),
        swap_total=int(host["swap_total"]),
        swap_used=int(host["swap_used"]),
        swap_percent=float(host["swap_percent"]),
        load_1=float(host["load_1"]),
        load_5=float(host["load_5"]),
        load_15=float(host["load_15"]),
        process_count=int(host["process_count"]),
        active_user_count=int(host["active_user_count"]),
        alert_count=int(host["alert_count"]),
        top_users=[
            TopUserSnapshot(
                username=str(user["username"]),
                cpu_percent=float(user["cpu_percent"]),
                memory_bytes=int(user["memory_bytes"]),
                process_count=int(user["process_count"]),
                alert_status=str(user["alert_status"]),
            )
            for user in sorted(users, key=lambda item: float(item["cpu_percent"]), reverse=True)[:10]
        ],
    )


@router.get("/history", response_model=OverviewHistoryResponse)
def get_overview_history(
    range_value: str = Query(default="1h", alias="range", pattern="^(1h|6h|24h|7d)$")
) -> OverviewHistoryResponse:
    points = runtime.get_overview_history(range_value)
    return OverviewHistoryResponse(
        range=range_value,
        points=[
            OverviewHistoryPoint(
                timestamp=str(point["timestamp"]),
                cpu_percent=float(point["cpu_percent"]),
                memory_used=int(point["memory_used"]),
                swap_used=int(point["swap_used"]),
                load_1=float(point["load_1"]),
            )
            for point in points
        ],
    )
