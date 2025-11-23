from examples.homework.smart_home.base import Component, ComponentRegistry, Event, EventType, Mediator


class SmartHomeMediator(Mediator):
    def __init__(self):
        self.registry = ComponentRegistry()
        self._subscriptions = {}

    def register_component(self, name: str, component: Component) -> None:
        self.registry.register(name, component)
        supported_events = component.get_supported_events()
        for event_type, handler in supported_events.items():
            if event_type not in self._subscriptions:
                self._subscriptions[event_type] = []
            self._subscriptions[event_type].append(handler)

    def notify(self, event: Event) -> None:
        event_type = event.event_type
        handlers = self._subscriptions.get(event_type, [])
        for handler in handlers:
            try:
                handler(event)
            except Exception as e:
                print(e)


def main():
    from examples.homework.smart_home.light_controller import LightController
    from examples.homework.smart_home.music_system import MusicSystem
    from examples.homework.smart_home.security_system import SecuritySystem

    mediator = SmartHomeMediator()

    light_controller = LightController(1)
    mediator.register_component("light", light_controller)
    mediator.notify(event=Event(EventType.MOTION, sender_id=1, data={}))

    music_system = MusicSystem(1)
    mediator.register_component("music", music_system)
    mediator.notify(event=Event(EventType.MOVIE_THEATER, sender_id=1, data={}))

    security_system = SecuritySystem(1)
    mediator.register_component("security", security_system)
    mediator.notify(event=Event(EventType.ALARM, sender_id=1, data={}))

if __name__ == "__main__":
    main()
