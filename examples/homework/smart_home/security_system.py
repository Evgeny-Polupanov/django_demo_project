from collections.abc import Callable

from examples.homework.smart_home.base import Event, EventType
from examples.homework.smart_home.mediator import Component


class SecuritySystem(Component):
    def detect_motion(self, event: Event):
        print("Motion detected")

    def start_alarm(self, event: Event):
        print("SMS sent: Alarm!")
        print("Video recorded")

    def get_supported_events(self) -> dict[EventType, Callable]:
        return {
            EventType.ALARM: self.start_alarm
        }
