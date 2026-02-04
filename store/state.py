class State:
    DAILY_R1_QUOTA = 10      # max 10 discounts per day for testing
    used_quota = 0          # currently used
    reserved_requests = set()

STATE = State()
