from examples.homework.smart_home.mediator import Component


class SecuritySystem(Component):
    def detect_motion(self):
        print("Motion detected")

    def send_notification(self, message):
        print(f"Notification sent: {message}")

    def send_sms(self, message):
        print(f"SMS sent: {message}")

    def record_video(self):
        print("Video recorded")
