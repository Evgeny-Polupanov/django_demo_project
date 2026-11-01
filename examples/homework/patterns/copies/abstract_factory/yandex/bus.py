from examples.homework.patterns.copies.abstract_factory.base import EventBus


class YandexBus(EventBus):
    def publish(self, topic: str, payload: dict) -> None:
        print(f"Yandex {topic}: {payload}")
