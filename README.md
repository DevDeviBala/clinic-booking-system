# Event-Driven Transaction Workflow for Medical Clinic Booking System

## Objective

The objective of this project is to design and implement an event-driven backend
system that handles medical clinic booking transactions with:

- Business rule enforcement
- Distributed transaction management
- Failure handling with compensation logic
- Real-time processing visibility

The system demonstrates the SAGA Choreography pattern using independent services
communicating via events.

## High-Level Architecture

The system follows an event-driven architecture where multiple independent services
communicate through domain events using an in-memory event bus.

There is NO central orchestrator.
Each service:
- Listens to specific events
- Performs its business logic
- Publishes the next event in the workflow

User (CLI)
   |
START_REQUEST
   ↓
PricingService
   |
PRICING_CALCULATED
   ↓
QuotaService
   |
QUOTA_RESERVED / REQUEST_REJECTED
   ↓
BookingService
   |
BOOKING_CONFIRMED / BOOKING_FAILED
   ↓
CompensationService (only on failure)
   ↓
ResultService


## Why Event-Driven Architecture?

An event-driven approach was chosen because:

- Services remain loosely coupled
- Failures can be handled independently
- The system can be scaled horizontally
- It aligns well with cloud-native systems such as GCP Pub/Sub

Each service reacts to events rather than direct method calls,
which simulates real-world distributed systems.

### PricingService

Responsibilities:
- Calculate base price of selected services
- Determine R1 discount eligibility

Business Rule R1:
Apply 12% discount if:
- User is female AND today is their birthday
- OR total service price exceeds ₹1000

### QuotaService

Responsibilities:
- Enforce system-wide daily discount limit (R2)
- Track R1 discounts applied per day

If quota is exhausted:
- Request is rejected
- No further services are executed

This service ensures fairness and prevents overuse of discounts.

### BookingService

Responsibilities:
- Finalize the booking
- Apply discount if eligible
- Generate booking reference ID

This service may fail intentionally to simulate real-world system errors.

### CompensationService

Responsibilities:
- Roll back previously completed steps
- Release reserved discount quota

This service is triggered ONLY when a failure occurs
after a successful quota reservation.

### ResultService

Responsibilities:
- Display final booking result to the user
- Show clear success or failure message
- Display reference ID and final price

## Business Rules

### R1 – Discount Rule
Apply 12% discount if:
- User is female AND today is their birthday
- OR base price > ₹1000

### R2 – Daily Discount Quota Rule
- Maximum K discounts per day (configurable)
- Applies only to R1-eligible requests
- If quota exhausted → request rejected
- Quota resets at midnight IST (simulated locally)

## Observability & Logging

The system uses structured JSON logging to track:

- Event flow
- Service execution
- Failure points
- Compensation actions

Each log contains:
- timestamp
- service name
- event type
- request_id
- status and message

Log rotation is enabled to prevent unbounded file growth.

## Assumptions

- Services are simulated within a single runtime
- CLI simulates real-time processing synchronously
- Daily quota reset is simulated locally
- In production, GCP Pub/Sub and Cloud Scheduler would be used

## Test Scenarios

### Test Case 1 – Successful Booking
- R1 eligible
- Quota available
- Booking succeeds

### Test Case 2 – Discount Quota Exhausted
- R1 eligible
- Quota exhausted
- Request rejected before booking

### Test Case 3 – Booking Failure with Compensation
- R1 eligible
- Quota reserved
- Booking fails
- Quota released via compensation
