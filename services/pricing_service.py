from core.events import PRICING_CALCULATED
from core.logger import log

def pricing_service(data, bus):
    request_id = data.get("id")

    # Log service start
    log(
        "PricingService",
        "START_REQUEST",
        request_id=request_id,
        message="Pricing service started"
    )

    # Calculate total price
    total_price = sum(data["service_prices"])
    data["base_price"] = total_price

    # Determine R1 discount eligibility
    data["r1_eligible"] = (
        (data.get("gender") == "F" and data.get("birthday") is True)
        or total_price > 1000
    )

    if data["r1_eligible"]:
        log(
            "PricingService",
            "PRICING_CALCULATED",
            request_id=request_id,
            status="R1 Eligible",
            message="Discount can be applied",
            extra={"total_price": total_price}
        )
    else:
        log(
            "PricingService",
            "PRICING_CALCULATED",
            request_id=request_id,
            status="R1 Not eligible",
            message="No discount",
            extra={"total_price": total_price}
        )

    # Publish event to next service
    bus.publish(PRICING_CALCULATED, data)
