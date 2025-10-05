import re
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass
from typing import Protocol


@dataclass
class EmailMessage:
    to: Sequence[str]
    subject: str
    text: str | None = None
    html: str | None = None
    headers: Mapping[str, str] | None = None


class EmailSender(Protocol):
    def send(self, msg: EmailMessage) -> str:
        pass


class EmailError(Exception):
    pass


class SendboxClient:
    def __init__(self, api_key: str):
        pass

    def deliver(self, *, recipients: list[str], subject: str, body_text: str | None, body_html: str | None) -> dict:
        return {"id": "sb_123"}


class MailGunish:
    def __init__(self, domain: str, token: str):
        pass

    def send_message(self, data: dict) -> tuple[int, dict]:
        return 200, {"message": "Queued. ID=mg_456"}


class AmazonicSES:
    def __init__(self, creds: tuple[str, str]):
        pass

    def send_email(self, destination: list[str], content: dict) -> str:
        return "ses_789"


class SendboxClientAdapter:
    def __init__(self, client: SendboxClient):
        self.client = client

    def send(self, msg: EmailMessage) -> str:
        message = (
            self.client.deliver(recipients=list(msg.to), subject=msg.subject, body_text=msg.text, body_html=msg.html))
        if message["id"]:
            return message["id"]
        raise EmailError("Message error")


class MailGunishAdapter:
    success_code = 200

    def __init__(self, client: MailGunish):
        self.client = client

    def send(self, msg: EmailMessage) -> str:
        (code, message) = self.client.send_message(asdict(msg))
        if code == self.success_code:
            message_str = message["message"]
            match = re.search(r"ID=([^&]+)", message_str)
            return match.group(1)
        raise EmailError("Message error")


class AmazonicSESAdapter:
    def __init__(self, client: AmazonicSES):
        self.client = client

    def send(self, msg: EmailMessage) -> str:
        message_id = (
            self.client.send_email
            (destination=list(msg.to), content={key: value for key, value in asdict(msg).items() if key != "to"}))
        if message_id:
            return message_id
        raise EmailError("Message error")


class EmailService:
    def __init__(self, sender: EmailSender):
        self.sender = sender

    def send(self, msg: EmailMessage) -> str:
        return self.sender.send(msg)


sendbox_service = SendboxClientAdapter(SendboxClient("api_key_1"))
mail_gunish_service = MailGunishAdapter(MailGunish("domain_1", "token_1"))
amazonic_ses_service = AmazonicSESAdapter(AmazonicSES(("user", "password")))

sendbox_id = sendbox_service.send(
    EmailMessage(["1", "2", "3"], "subject", "text", "html", {"header1": "1", "header2": "2"})
)
mail_gunish_id = mail_gunish_service.send(
    EmailMessage(["1", "2", "3"], "subject", "text", "html", {"header1": "1", "header2": "2"})
)
amazonic_ses_id = amazonic_ses_service.send(
    EmailMessage(["1", "2", "3"], "subject", "text", "html", {"header1": "1", "header2": "2"})
)

print(sendbox_id)
print(mail_gunish_id)
print(amazonic_ses_id)
