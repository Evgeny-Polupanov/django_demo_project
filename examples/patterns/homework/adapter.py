from collections.abc import Mapping, Sequence
from dataclasses import dataclass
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
        return ""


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


class EmailAdapter:
    def __init__(self, sender):
        pass
