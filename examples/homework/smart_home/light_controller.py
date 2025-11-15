from collections.abc import Callable

from examples.homework.smart_home.base import Event, EventType
from examples.homework.smart_home.mediator import Component


class LightController(Component):
    def turn_light_on(self, event: Event) -> None:
        print("The light is turned on")

    def turn_light_off(self, event: Event) -> None:
        print("The light is turned off")

    def turn_alarm_light_on(self, event: Event) -> None:
        print("The alarm light is turned on")

    def get_supported_events(self) -> dict[EventType, Callable]:
        """Объявляет поддерживаемые события и их обработчики."""
        return {
            EventType.MOTION: self.turn_light_on,
            EventType.ALARM: self.turn_alarm_light_on,
            EventType.MOVIE_THEATER: self.turn_light_off,
        }
