# notifications_new.py
from typing import Protocol


class Notifier(Protocol):
    def send(self, to: str, subject: str, body: str) -> None: ...

# Готовая сторонняя библиотека, которую мы НЕ можем/не хотим менять
class ThirdPartyMailer:
    def __init__(self, endpoint: str): self.endpoint = endpoint
    def send(self, to: str, subject: str, body: str) -> None:
        print(f"[3P {self.endpoint}] -> {to}: {subject}\n{body}")

# Наш клиент теперь принимает ЛЮБОЙ объект, у которого ЕСТЬ метод send(...)
class UserService:
    def __init__(self, notifier: Notifier):   # <-- тип — Protocol
        self.notifier = notifier

    def welcome(self, user_email: str):
        self.notifier.send(user_email, "Welcome!", "Добро пожаловать в сервис.")

# Использование
svc = UserService(ThirdPartyMailer("https://mailer.example"))
svc.welcome("alice@example.com")

# В тесте — фейк без наследования
class FakeNotifier:
    def __init__(self): self.sent = []
    def send(self, to: str, subject: str, body: str) -> None:
        self.sent.append((to, subject, body))

fake = FakeNotifier()
svc_test = UserService(fake)
svc_test.welcome("bob@example.com")
assert ("bob@example.com", "Welcome!", "Добро пожаловать в сервис.") in fake.sent
