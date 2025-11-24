class ServiceRegistry:
    def __init__(self):
        """Initialize a registry."""
        self.services = {}

    def register(self, name: str, service):
        self.services[name] = service

    def get(self, name: str):
        if name not in self.services:
            raise ValueError("Service not found.")
        return self.services[name]


class Task:
    def send(self):
        print("Task is sent.")


class Notification:
    def send(self):
        print("Notification is sent.")


class Message:
    def send(self):
        print("Message is sent.")

service_registry = ServiceRegistry()

task = Task()
notification = Notification()
message = Message()

service_registry.register("task", task)
service_registry.register("notification", notification)
service_registry.register("message", message)

task_sender = service_registry.get("task")
notification_sender = service_registry.get("notification")
message_sender = service_registry.get("message")

task_sender.send()
notification_sender.send()
message_sender.send()
