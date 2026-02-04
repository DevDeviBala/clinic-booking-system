from core.events import BOOKING_CONFIRMED, BOOKING_FAILED
from core.logger import log

def booking_service(data, bus):
    request_id = data.get("id")

    # Log service start
    log(
        "BookingService",
        "START_REQUEST",
        request_id=request_id,
        message="Booking service started"
    )

    # Simulate a forced failure (negative scenario)
    if data.get("force_fail"):
        data["status"] = "FAILED"
        data["error"] = "Booking failed due to system error"
        log(
            "BookingService",
            "BOOKING_FAILED",
            request_id=request_id,
            status="FAILED",
            message=data["error"]
        )
        bus.publish(BOOKING_FAILED, data)
        return

    # Apply discount only if R1 eligible AND quota reserved
    discount_applied = data.get("r1_eligible", False)
    final_price = data["base_price"]

    if discount_applied:
        final_price = int(final_price * 0.88)  # 12% discount

    # Update request data
    data["discount_applied"] = discount_applied
    data["final_price"] = final_price
    data["booking_id"] = f"BOOK-{data['id']}"
    data["status"] = "SUCCESS"

    # Log successful booking
    log(
        "BookingService",
        "BOOKING_CONFIRMED",
        request_id=request_id,
        status="SUCCESS",
        message="Booking succeeded",
        extra={
            "base_price": data["base_price"],
            "discount_applied": discount_applied,
            "final_price": final_price,
            "booking_id": data["booking_id"]
        }
    )

    # Publish event to next service
    bus.publish(BOOKING_CONFIRMED, data)
