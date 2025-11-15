from examples.homework.smart_home.mediator import Component


class WindowController(Component):
    def open_window(self):
        print("Opening window")

    def close_window(self):
        print("Closing window")

    def close_curtains(self):
        print("Closing curtains")
