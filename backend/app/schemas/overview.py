from pydantic import BaseModel


class TopUserSnapshot(BaseModel):
    username: str
    cpu_percent: float
    memory_bytes: int
    process_count: int
    alert_status: str


class OverviewRealtimeResponse(BaseModel):
    host_id: str
    hostname: str
    cpu_count: int
    cpu_percent: float
    memory_total: int
    memory_used: int
    memory_available: int
    memory_percent: float
    swap_total: int
    swap_used: int
    swap_percent: float
    load_1: float
    load_5: float
    load_15: float
    process_count: int
    active_user_count: int
    alert_count: int
    top_users: list[TopUserSnapshot]


class OverviewHistoryPoint(BaseModel):
    timestamp: str
    cpu_percent: float
    memory_used: int
    swap_used: int
    load_1: float


class OverviewHistoryResponse(BaseModel):
    range: str
    points: list[OverviewHistoryPoint]
