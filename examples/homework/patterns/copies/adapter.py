from typing import Protocol


class Notifier(Protocol):
    def send(self, to: str, subject: str, body: str) -> None:
        pass


class SendGridClient:
    def __init__(self, api_key: str):
        self.api_key = api_key

    def send_email(self, to: str, subject: str, html: str) -> None:
        print(f"[SendGrid] to={to} subject={subject} html={html[:30]}...")


class SlackWebhook:
    def __init__(self, url: str):
        self.url = url

    def post_message(self, channel: str, text: str) -> None:
        print(f"[Slack] channel={channel} text={text}")


class SendGridAdapter:
    def __init__(self, client: SendGridClient):
        self.client = client

    def send(self, to: str, subject: str, body: str) -> None:
        html = f"<p>{body}</p>"
        self.client.send_email(to, subject, html)


class SlackAdapter:
    def __init__(self, webhook: SlackWebhook):
        self.webhook = webhook

    def send(self, to: str, subject: str, body: str) -> None:
        text = f"*{subject}*\n{body}"
        self.webhook.post_message(to, text)


class UserService:
    def __init__(self, notifier: Notifier):
        self.notifier = notifier

    def welcome(self, user_contact: str) -> None:
        self.notifier.send(user_contact, "Hello!", "Welcome to the service!")


if __name__ == "__main__":
    email_notifier = SendGridAdapter(SendGridClient("SG.x"))
    slack_notifier = SlackAdapter(SlackWebhook("https://hooks.slack.com/"))

    service1 = UserService(email_notifier)
    service1.welcome("alice@alice.com")

    service2 = UserService(slack_notifier)
    service2.welcome("bob@bob")
