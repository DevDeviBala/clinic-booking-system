from core.events import BOOKING_FAILED, QUOTA_RESERVED
from store.state import STATE
from core.logger import log

def compensation_service(data, bus):
    request_id = data.get("id")

    # Log start of compensation
    log(
        "CompensationService",
        "START_REQUEST",
        request_id=request_id,
        message="Compensation service triggered"
    )

    # Release quota if it was reserved
    if data.get("r1_eligible") and request_id in STATE.reserved_requests:
        STATE.used_quota -= 1
        STATE.reserved_requests.remove(request_id)
        log(
            "CompensationService",
            "QUOTA_RELEASED",   
            request_id=request_id,
            status="COMPENSATED",
            message="Quota released successfully",
            extra={
                "used_quota": STATE.used_quota,
                "daily_quota": STATE.DAILY_R1_QUOTA
            }
        )
