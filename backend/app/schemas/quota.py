from pydantic import BaseModel


class QuotaListItem(BaseModel):
    username: str
    uid: int
    cpu_limit_type: str
    cpu_limit_value: float | None
    memory_limit_bytes: int | None
    pids_limit: int | None
    source_type: str
    is_enforced: bool


class QuotaListResponse(BaseModel):
    items: list[QuotaListItem]


class QuotaSyncResponse(BaseModel):
    status: str
    detail: str

