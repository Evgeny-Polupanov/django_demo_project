from examples.patterns.abstract_factory.base import EventBus


class InMemoryEventBus(EventBus):
    def __init__(self): self.messages = []
    def publish(self, topic: str, payload: dict) -> None:
        self.messages.append((topic, payload))
        print(f"[InMemoryBus] {topic}: {payload}")
