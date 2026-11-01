from examples.homework.smart_home.mediator import Component


class Thermostat(Component):
    def switch_temperature(self, value):
        print(f"The temperature is now {value} degrees Celsius")
