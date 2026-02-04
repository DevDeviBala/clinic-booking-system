class EventBus:
    def __init__(self):
        self.subscribers = {}

    def subscribe(self, event_name, handler):
        self.subscribers.setdefault(event_name, []).append(handler)

    def publish(self, event_name, data):
        print(f"EVENT PUBLISHED: {event_name}")
        for handler in self.subscribers.get(event_name, []):
            handler(data)