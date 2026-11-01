# Клиентскому коду нужно отправлять уведомления, но сторонние библиотеки
# имеют разные интерфейсы. Мы тащим их детали прямо в бизнес-логику.

class SendGridClient:
    def __init__(self, api_key: str): self.api_key = api_key
    def send_email(self, to: str, subject: str, html: str) -> None:
        print(f"[SendGrid] to={to} subj={subject} html={html[:30]}...")

class SlackWebhook:
    def __init__(self, url: str): self.url = url
    def post_message(self, channel: str, text: str) -> None:
        print(f"[Slack] channel={channel} text={text}")

class UserService:
    def __init__(self, channel: str, sendgrid: SendGridClient | None = None, slack: SlackWebhook | None = None):
        self.channel = channel    # "email" | "slack"
        self.sendgrid = sendgrid
        self.slack = slack

    def welcome(self, user_contact: str) -> None:
        subject = "Welcome!"
        body = "Добро пожаловать в сервис."

        # Всякий раз — ветвления и знание сторонних API
        if self.channel == "email":
            if not self.sendgrid:
                raise RuntimeError("SendGrid not configured")
            # маппинг наших данных -> параметры библиотеки
            self.sendgrid.send_email(to=user_contact, subject=subject, html=f"<p>{body}</p>")
        elif self.channel == "slack":
            if not self.slack:
                raise RuntimeError("Slack not configured")
            # другой маппинг
            self.slack.post_message(channel=user_contact, text=f"*{subject}*\n{body}")
        else:
            raise ValueError("unknown channel")

# --- Демонстрация ---
if __name__ == "__main__":
    svc1 = UserService("email", sendgrid=SendGridClient("SG.x"))
    svc1.welcome("alice@example.com")

    svc2 = UserService("slack", slack=SlackWebhook("https://hooks.slack.com/..."))
    svc2.welcome("#general")
