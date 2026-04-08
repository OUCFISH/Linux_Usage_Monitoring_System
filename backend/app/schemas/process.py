from pydantic import BaseModel


class ProcessListItem(BaseModel):
    username: str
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


class ProcessListResponse(BaseModel):
    items: list[ProcessListItem]
    filters: dict[str, object]

