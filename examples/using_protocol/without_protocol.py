from abc import ABC, abstractmethod


class Notifier(ABC):
    @abstractmethod
    def send(self, to: str, subject: str, body: str) -> None: ...

class EmailNotifier(Notifier):
    def __init__(self, smtp_host: str):
        self.smtp_host = smtp_host

    def send(self, to: str, subject: str, body: str) -> None:
        print(f"[EMAIL via {self.smtp_host}] -> {to}: {subject}\n{body}")

class SMSNotifier(Notifier):
    def __init__(self, provider: str):
        self.provider = provider

    def send(self, to: str, subject: str, body: str) -> None:
        print(f"[SMS via {self.provider}] -> {to}: {subject}: {body[:60]}")

# Клиент жёстко привязан к абстракции Notifier (наследование)
class UserService:
    def __init__(self, notifier: Notifier):
        self.notifier = notifier

    def welcome(self, user_email: str):
        self.notifier.send(user_email, "Welcome!", "Добро пожаловать в сервис.")
