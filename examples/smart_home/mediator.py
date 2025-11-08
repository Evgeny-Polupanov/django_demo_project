from examples.smart_home.base import Component, Event, EventType, Mediator
from examples.smart_home.light_controller import LightController
from examples.smart_home.music_system import MusicSystem
from examples.smart_home.security_system import SecuritySystem
from examples.smart_home.thermostat import Thermostat
from examples.smart_home.window_controller import WindowController


class SmartHomeMediator(Mediator):
    def __init__(self):
        self.light_controller: LightController | None = None
        self.thermostat: Thermostat | None = None
        self.security_system: SecuritySystem | None = None
        self.music_system: MusicSystem | None = None
        self.window_controller: WindowController | None = None

    def set_components(self, light_controller: LightController, thermostat: Thermostat,
                       security_system: SecuritySystem, music_system: MusicSystem, window_controller: WindowController):
        self.light_controller = light_controller
        self.thermostat = thermostat
        self.security_system = security_system
        self.music_system = music_system
        self.window_controller = window_controller

    def notify(self, sender: Component, event: Event) -> None:
        match event.event_type:
            case EventType.MOTION:
                self._handle_motion()
            case EventType.TEMPERATURE_CHANGE:
                self._handle_temperature_change()
            case EventType.MOVIE_THEATER:
                self._handle_movie_theater()
            case EventType.ALARM:
                self._handle_alarm()

    def _handle_motion(self) -> None:
        self.light_controller.turn_light_on()
        self.security_system.send_notification("Motion detected")

    def _handle_temperature_change(self) -> None:
        self.thermostat.switch_temperature(25)
        self.window_controller.close_window()

    def _handle_movie_theater(self) -> None:
        self.light_controller.turn_light_off()
        self.music_system.play_music()
        self.window_controller.close_curtains()

    def _handle_alarm(self) -> None:
        self.light_controller.turn_alarm_light_on()
        self.security_system.send_sms("Alarm detected")
        self.security_system.record_video()


def main():
    mediator = SmartHomeMediator()

    light_controller = LightController(mediator, 1)
    thermostat = Thermostat(mediator, 1)
    security_system = SecuritySystem(mediator, 1)
    music_system = MusicSystem(mediator, 1)
    window_controller = WindowController(mediator, 1)

    mediator.set_components(light_controller, thermostat, security_system, music_system, window_controller)