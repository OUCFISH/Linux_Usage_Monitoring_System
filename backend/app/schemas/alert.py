from pydantic import BaseModel


class AlertItem(BaseModel):
    id: int
    target_type: str
    target_key: str
    severity: str
    status: str
    current_value: float
    threshold_value: float
    started_at: str
    recovered_at: str | None
    rule_name: str


class AlertListResponse(BaseModel):
    items: list[AlertItem]


class AlertSummaryResponse(BaseModel):
    total: int
    active: int
    recovered: int
    critical: int
    warning: int

