from collections.abc import Callable

from examples.homework.smart_home.base import Event, EventType
from examples.homework.smart_home.mediator import Component


class MusicSystem(Component):
    def play_music(self, event: Event) -> None:
        print("Playing music")

    def get_supported_events(self) -> dict[EventType, Callable]:
        return {
            EventType.MOVIE_THEATER: self.play_music,
        }
