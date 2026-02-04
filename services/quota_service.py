from core.events import PRICING_CALCULATED, QUOTA_RESERVED, REQUEST_REJECTED
from store.state import STATE
from core.logger import log

def quota_service(data, bus):
    request_id = data.get("id")

    # Skip quota check if not R1 eligible
    if not data.get("r1_eligible"):
        log(
            "QuotaService",
            "QUOTA_SKIPPED",
            request_id=request_id,
            message="Not R1 eligible, skipping quota check"
        )
        bus.publish(QUOTA_RESERVED, data)
        return

    # Check if daily quota is exhausted
    if STATE.used_quota >= STATE.DAILY_R1_QUOTA:
        data["status"] = "FAILED"
        data["error"] = "Daily discount quota reached. Please try again tomorrow."
        log(
            "QuotaService",
            "REQUEST_REJECTED",
            request_id=request_id,
            status="FAILED",
            message=data["error"],
            extra={
                "used_quota": STATE.used_quota,
                "daily_quota": STATE.DAILY_R1_QUOTA
            }
        )
        bus.publish(REQUEST_REJECTED, data)
        return

    # Reserve quota for this request
    STATE.used_quota += 1
    STATE.reserved_requests.add(request_id)
    log(
        "QuotaService",
        "QUOTA_RESERVED",
        request_id=request_id,
        status="RESERVED",
        message="Quota reserved successfully",
        extra={
            "used_quota": STATE.used_quota,
            "daily_quota": STATE.DAILY_R1_QUOTA
        }
    )

    # Publish event to next service
    bus.publish(QUOTA_RESERVED, data)
