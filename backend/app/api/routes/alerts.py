from fastapi import APIRouter, Query

from alert_engine.rules import evaluate_alerts
from app.schemas.alert import AlertItem, AlertListResponse, AlertSummaryResponse


router = APIRouter()


@router.get("", response_model=AlertListResponse)
def list_alerts(
    status: str | None = Query(default=None),
    severity: str | None = Query(default=None),
    target_type: str | None = Query(default=None),
) -> AlertListResponse:
    alerts = evaluate_alerts()
    items: list[AlertItem] = []
    for index, alert in enumerate(alerts, start=1):
        if severity and alert["severity"] != severity:
            continue
        if target_type and alert["target_type"] != target_type:
            continue
        alert_status = status or "active"
        if status and alert_status != "active":
            continue
        items.append(
            AlertItem(
                id=index,
                target_type=str(alert["target_type"]),
                target_key=str(alert["target_key"]),
                severity=str(alert["severity"]),
                status=alert_status,
                current_value=0.0,
                threshold_value=0.0,
                started_at="",
                recovered_at=None,
                rule_name=f"{alert['target_type']}_usage_alert",
            )
        )
    return AlertListResponse(items=items)


@router.get("/summary", response_model=AlertSummaryResponse)
def get_alert_summary() -> AlertSummaryResponse:
    alerts = evaluate_alerts()
    critical = sum(1 for alert in alerts if alert["severity"] == "critical")
    warning = sum(1 for alert in alerts if alert["severity"] == "warning")
    return AlertSummaryResponse(
        total=len(alerts),
        active=len(alerts),
        recovered=0,
        critical=critical,
        warning=warning,
    )

