from pydantic import BaseModel


class UserListItem(BaseModel):
    username: str
    uid: int
    cpu_percent: float
    memory_bytes: int
    process_count: int
    active_process_count: int
    active_command_count: int
    alert_status: str


class UserListResponse(BaseModel):
    page: int
    page_size: int
    total: int
    items: list[UserListItem]
    filters: dict[str, object]


class UserDetailResponse(BaseModel):
    username: str
    uid: int | None
    groups: list[str]
    cpu_percent: float
    memory_bytes: int
    process_count: int
    active_process_count: int
    active_command_count: int
    alert_status: str
    alert_count: int


class UserHistoryPoint(BaseModel):
    timestamp: str
    cpu_percent: float
    memory_bytes: int
    process_count: int


class UserHistoryResponse(BaseModel):
    username: str
    range: str
    points: list[UserHistoryPoint]


class UserProcessItem(BaseModel):
    pid: int
    ppid: int
    status: str
    cpu_percent: float
    memory_bytes: int
    started_at: str
    runtime_seconds: int
    command_name: str
    command_line: str
    cgroup_path: str


class UserProcessesResponse(BaseModel):
    username: str
    items: list[UserProcessItem]


class UserQuotaResponse(BaseModel):
    username: str
    cpu_limit_type: str
    cpu_limit_value: float | None
    memory_limit_bytes: int | None
    pids_limit: int | None
    source_type: str
    is_enforced: bool
