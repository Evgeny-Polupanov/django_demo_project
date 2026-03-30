# notifications_after.py
# Вводим единый целевой интерфейс Notifier (то, что «нужно бизнесу»).
# Под каждого провайдера пишем адаптер, который приводит его API к нашему.

from typing import Protocol


# === Целевой интерфейс (то, чего хочет наш домен) ===
class Notifier(Protocol):
    def send(self, to: str, subject: str, body: str) -> None: ...

# === Сторонние библиотеки (как были) ===
class SendGridClient:
    def __init__(self, api_key: str): self.api_key = api_key
    def send_email(self, to: str, subject: str, html: str) -> None:
        print(f"[SendGrid] to={to} subj={subject} html={html[:30]}...")

class SlackWebhook:
    def __init__(self, url: str): self.url = url
    def post_message(self, channel: str, text: str) -> None:
        print(f"[Slack] channel={channel} text={text}")

# === Адаптеры (каждый реализует наш целевой интерфейс) ===
class SendGridAdapter:
    def __init__(self, client: SendGridClient):
        self.client = client
    def send(self, to: str, subject: str, body: str) -> None:
        html = f"<p>{body}</p>"
        self.client.send_email(to=to, subject=subject, html=html)

class SlackAdapter:
    def __init__(self, webhook: SlackWebhook):
        self.webhook = webhook
    def send(self, to: str, subject: str, body: str) -> None:
        text = f"*{subject}*\n{body}"
        self.webhook.post_message(channel=to, text=text)

# === Бизнес-сервис знает только интерфейс Notifier ===
class UserService:
    def __init__(self, notifier: Notifier):
        self.notifier = notifier

    def welcome(self, user_contact: str) -> None:
        self.notifier.send(user_contact, "Welcome!", "Добро пожаловать в сервис.")

# --- Демонстрация ---
if __name__ == "__main__":
    email_notifier = SendGridAdapter(SendGridClient("SG.x"))
    slack_notifier = SlackAdapter(SlackWebhook("https://hooks.slack.com/..."))

    svc1 = UserService(email_notifier)
    svc1.welcome("alice@example.com")

    svc2 = UserService(slack_notifier)
    svc2.welcome("#general")
