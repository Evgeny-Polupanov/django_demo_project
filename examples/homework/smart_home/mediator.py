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
    mediator = SmartHomeMediator()

    light_controller = LightController(1)
    mediator.register_component("light", light_controller)
    mediator.notify(event=Event(EventType.MOTION, sender_id=1, data={}))

    # thermostat = Thermostat(mediator, 1)
    # security_system = SecuritySystem(mediator, 1)
    # music_system = MusicSystem(mediator, 1)
    # window_controller = WindowController(mediator, 1)
    #
    # mediator.set_components(light_controller, thermostat, security_system, music_system, window_controller)

if __name__ == "__main__":
    main()
