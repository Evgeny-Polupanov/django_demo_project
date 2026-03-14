from examples.patterns.abstract_factory.base import EventBus


class SnsEventBus(EventBus):
    def publish(self, topic: str, payload: dict) -> None:
        print(f"[SNS] {topic}: {payload}")
