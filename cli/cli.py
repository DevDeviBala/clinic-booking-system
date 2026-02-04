from datetime import datetime
import uuid
from core.event_bus import EventBus
from core.events import START_REQUEST, PRICING_CALCULATED, QUOTA_RESERVED, REQUEST_REJECTED, BOOKING_CONFIRMED, BOOKING_FAILED
from services.pricing_service import pricing_service
from services.quota_service import quota_service
from services.booking_service import booking_service
from services.compensation_service import compensation_service
from services.result_service import result_service
from store.state import STATE
from store.services_catalog import SERVICES

def start_cli():
    bus = EventBus()

    # Wire services to events
    bus.subscribe(START_REQUEST, lambda data: pricing_service(data, bus))
    bus.subscribe(PRICING_CALCULATED, lambda data: quota_service(data, bus))
    bus.subscribe(QUOTA_RESERVED, lambda data: booking_service(data, bus))
    bus.subscribe(BOOKING_FAILED, lambda data: compensation_service(data, bus))
    bus.subscribe(BOOKING_CONFIRMED, lambda data: result_service(data))
    bus.subscribe(REQUEST_REJECTED, lambda data: result_service(data))
    bus.subscribe(BOOKING_FAILED, lambda data: result_service(data))

    # Collect user input
    print("=== Welcome to Medical Clinic Booking CLI ===")

    name = input("Enter your name: ")

    while True:
        gender = input("Enter your gender (M/F): ").upper()
        if gender in SERVICES:
            break
        print("\nInvalid gender. Please enter M or F.")
    
    while True:
        dob_input = input("Enter your date of birth (YYYY-MM-DD): ")
        try:
            dob = datetime.strptime(dob_input, "%Y-%m-%d")
            break
        except ValueError:
            print("\nInvalid date format. Use YYYY-MM-DD.")

    today = datetime.today() 
    birthday_today = (dob.day == today.day and dob.month == today.month)

    print("\nAvailable Medical Services:")
    catalog = SERVICES[gender.upper()]
    service_map = {service["id"]: service for service in catalog}

    for service in catalog:
        print(f"{service['id']}. {service['name']} – {service['price']}")

    while True:
        selected_input = input(
            "\nSelect services (enter numbers separated by commas): "
        )

        try:
            selected_ids = [int(x.strip()) for x in selected_input.split(",")]
        except ValueError:
            print("\nInvalid input. Please enter numbers only.")
            continue

        selected_services = []
        selected_prices = []
        invalid_ids = []

        for service_id in selected_ids:
            if service_id not in service_map:
                invalid_ids.append(service_id)
            else:
                service = service_map[service_id]
                selected_services.append(service["name"])
                selected_prices.append(service["price"])

        if invalid_ids:
            print("\nInvalid service selection")
            print(f"Selected services not available: {invalid_ids}")
            print("Please choose from the listed services only.\n")
            continue

        if not selected_services:
            print("\nPlease select at least one service.")
            continue

        break

    request_id = f"REQ-{uuid.uuid4().hex[:8]}"

    request = {
        "id": request_id,
        "name": name,
        "gender": gender.upper(),
        "birthday": birthday_today,
        "services": selected_services,
        "service_prices": selected_prices,
        "force_fail": False  # to simulate failure
    }

    print("\nSubmitting booking request...\n")
    bus.publish(START_REQUEST, request)
