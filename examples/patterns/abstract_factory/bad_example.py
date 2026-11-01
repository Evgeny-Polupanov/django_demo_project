from dataclasses import dataclass


@dataclass
class File:
    name: str
    content: bytes

# --- Конкретные реализации ---
class S3BlobStore:
    def upload(self, file: File) -> str:
        print(f"[S3] put {file.name}")
        return f"s3://bucket/{file.name}"

class DiskBlobStore:
    def upload(self, file: File) -> str:
        print(f"[Disk] save {file.name}")
        return f"file:///var/app/{file.name}"

class S3UrlSigner:
    def sign(self, uri: str) -> str:
        return f"https://s3.aws/{uri}?sig=aws"

class NoopUrlSigner:
    def sign(self, uri: str) -> str:
        return f"http://localhost/{uri}"

class SnsEventBus:
    def publish(self, topic: str, payload: dict) -> None:
        print(f"[SNS] {topic}: {payload}")

class InMemoryEventBus:
    def __init__(self): self.messages = []
    def publish(self, topic: str, payload: dict) -> None:
        self.messages.append((topic, payload))
        print(f"[InMemoryBus] {topic}: {payload}")

# --- Бизнес-сервис с расползанием if'ов ---
class AvatarService:
    def __init__(self, env: str):
        self.env = env  # "aws" | "local"

    def upload_avatar(self, user_id: int, file: File) -> str:
        """
        Вместо if/else могли бы быть огромные классы AWS/Local, которые содержали бы все нужные методы.
        Но в таком случае классы были бы слишком жирными и нарушали бы solid
        """
        # выбор хранилища
        if self.env == "aws":
            store = S3BlobStore()
        elif self.env == "local":
            store = DiskBlobStore()
        else:
            raise ValueError("unknown env")
        uri = store.upload(file)

        # выбор подписчика URL
        if self.env == "aws":
            signer = S3UrlSigner()
        else:
            signer = NoopUrlSigner()
        url = signer.sign(uri)

        # выбор шины событий
        if self.env == "aws":
            bus = SnsEventBus()
        else:
            bus = InMemoryEventBus()
        bus.publish("user.avatar.updated", {"user_id": user_id, "url": url})

        return url

# --- Демонстрация ---
svc_local = AvatarService(env="local")
svc_local.upload_avatar(1, File("me.png", b"..."))

svc_aws = AvatarService(env="aws")
svc_aws.upload_avatar(2, File("me.png", b"..."))


"""
# Чем плох этот код?
Визуально плохо читается
Сложно тестировать
Снова зависим от конкретных классов

Снова вспомним SOLID, наш код нарушает:
- Наш export_orders невозможно "расширять" не меняя код
- Зависим от конкретных классов
"""
