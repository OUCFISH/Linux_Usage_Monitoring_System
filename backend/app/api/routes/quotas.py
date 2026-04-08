from fastapi import APIRouter

from collector.quota_reader import list_quota_usernames, list_real_usernames
from app.schemas.quota import QuotaListItem, QuotaListResponse, QuotaSyncResponse
from app.services.monitoring_runtime import runtime


router = APIRouter()


@router.get("", response_model=QuotaListResponse)
def list_quotas() -> QuotaListResponse:
    snapshot = runtime.get_latest()
    real_usernames = set(list_real_usernames())
    usernames = set(list_quota_usernames())
    usernames.update(real_usernames)
    usernames = {username for username in usernames if username in real_usernames}
    items: list[QuotaListItem] = []
    for username in sorted(usernames):
        matching_user = next((user for user in snapshot["users"] if str(user["username"]) == username), None)
        quota = runtime.get_user_quota(username)
        items.append(
            QuotaListItem(
                username=username,
                uid=int(quota["uid"]) if quota.get("uid") is not None else (
                    int(matching_user["uid"]) if matching_user and matching_user.get("uid") is not None else -1
                ),
                cpu_limit_type=str(quota["cpu_limit_type"]),
                cpu_limit_value=quota["cpu_limit_value"],
                memory_limit_bytes=quota["memory_limit_bytes"],
                pids_limit=quota["pids_limit"],
                source_type=str(quota["source_type"]),
                is_enforced=bool(quota["is_enforced"]),
            )
        )
    return QuotaListResponse(items=items)


@router.post("/sync", response_model=QuotaSyncResponse)
def sync_quotas() -> QuotaSyncResponse:
    return QuotaSyncResponse(status="accepted", detail="Quota sync task placeholder")
