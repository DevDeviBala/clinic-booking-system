from core.logger import log

def result_service(data):
    request_id = data.get("id")

    # Log the final result
    log(
        "ResultService",
        "FINAL_RESULT",
        request_id=request_id,
        status=data.get("status"),
        message="Booking completed" if data.get("status") == "SUCCESS" else "Booking failed",
        extra=data
    )

    print("\n==============================")

    if data.get("status") == "SUCCESS":
        print("BOOKING CONFIRMED")
        print(f"Name        : {data['name']}")
        print(f"Reference ID: {data['booking_id']}")
        print(f"Base Price  : {data['base_price']}")

        if data.get("discount_applied"):
            print("Discount    : 12% applied")
        else:
            print("Discount    : Not applied")

        print(f"Final Price : {data['final_price']}")

    else:
        print("BOOKING FAILED")
        print(f"Reason: {data['error']}")

    print("==============================\n")
