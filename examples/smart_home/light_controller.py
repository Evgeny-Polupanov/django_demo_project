from examples.smart_home.mediator import Component


class LightController(Component):
    def turn_light_on(self):
        print("The light is turned on")

    def turn_light_off(self):
        print("The light is turned off")

    def turn_alarm_light_on(self):
        print("The alarm light is turned on")
