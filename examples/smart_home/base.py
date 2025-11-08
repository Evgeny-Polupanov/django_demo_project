from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum


class EventType(Enum):
    MOTION = "motion"
    TEMPERATURE_CHANGE = "temperature_change"
    MOVIE_THEATER = "movie_theater"
    ALARM = "alarm"


@dataclass
class Event:
    event_type: EventType
    sender_id: int
    data: dict


class Mediator(ABC):
    @abstractmethod
    def notify(self, sender: "Component", event: Event) -> None:
        pass


class Component(ABC):
    def __init__(self, mediator: Mediator, component_id: int):
        self.mediator = mediator
        self.component_id = component_id

    def send_event(self, event_type: EventType, data: dict) -> None:
        event = Event(event_type, self.component_id, data)
        self.mediator.notify(self, event)




