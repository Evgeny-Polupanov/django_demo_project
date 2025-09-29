from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass

@dataclass
class File:
    name: str
    content: bytes

# --- Продукты (интерфейсы) ---
class BlobStore(ABC):
    @abstractmethod
    def upload(self, file: File) -> str: ...

class UrlSigner(ABC):
    @abstractmethod
    def sign(self, uri: str) -> str: ...

class EventBus(ABC):
    @abstractmethod
    def publish(self, topic: str, payload: dict) -> None: ...

# --- Конкретные продукты: семейство AWS ---
class S3BlobStore(BlobStore):
    def upload(self, file: File) -> str:
        print(f"[S3] put {file.name}")
        return f"s3://bucket/{file.name}"

class S3UrlSigner(UrlSigner):
    def sign(self, uri: str) -> str:
        return f"https://s3.aws/{uri}?sig=aws"

class SnsEventBus(EventBus):
    def publish(self, topic: str, payload: dict) -> None:
        print(f"[SNS] {topic}: {payload}")

# --- Конкретные продукты: семейство Local ---
class DiskBlobStore(BlobStore):
    def upload(self, file: File) -> str:
        print(f"[Disk] save {file.name}")
        return f"file:///var/app/{file.name}"

class NoopUrlSigner(UrlSigner):
    def sign(self, uri: str) -> str:
        return f"http://localhost/{uri}"

class InMemoryEventBus(EventBus):
    def __init__(self): self.messages = []
    def publish(self, topic: str, payload: dict) -> None:
        self.messages.append((topic, payload))
        print(f"[InMemoryBus] {topic}: {payload}")

# --- Абстрактная фабрика ---
class InfraFactory(ABC):
    @abstractmethod
    def create_blob_store(self) -> BlobStore: ...
    @abstractmethod
    def create_url_signer(self) -> UrlSigner: ...
    @abstractmethod
    def create_event_bus(self) -> EventBus: ...

# --- Конкретные фабрики (семейства совместимы по определению) ---
class AwsInfraFactory(InfraFactory):
    def create_blob_store(self) -> BlobStore: return S3BlobStore()
    def create_url_signer(self) -> UrlSigner: return S3UrlSigner()
    def create_event_bus(self) -> EventBus:   return SnsEventBus()

class LocalInfraFactory(InfraFactory):
    def create_blob_store(self) -> BlobStore: return DiskBlobStore()
    def create_url_signer(self) -> UrlSigner: return NoopUrlSigner()
    def create_event_bus(self) -> EventBus:   return InMemoryEventBus()

# --- Бизнес-сервис знает только интерфейсы и фабрику ---
class AvatarService:
    def __init__(self, infra: InfraFactory):
        self.store: BlobStore   = infra.create_blob_store()
        self.signer: UrlSigner  = infra.create_url_signer()
        self.bus: EventBus      = infra.create_event_bus()

    def upload_avatar(self, user_id: int, file: File) -> str:
        uri = self.store.upload(file)
        url = self.signer.sign(uri)
        self.bus.publish("user.avatar.updated", {"user_id": user_id, "url": url})
        return url

# --- Композиция в одном месте ---
def get_infra(env: str) -> InfraFactory:
    match env:
        case "aws":   return AwsInfraFactory()
        case "local": return LocalInfraFactory()
        case _:       raise ValueError("unknown env")

# --- Демонстрация ---
svc = AvatarService(get_infra("local"))
svc.upload_avatar(1, File("me.png", b"..."))

svc2 = AvatarService(get_infra("aws"))
svc2.upload_avatar(2, File("me.png", b"..."))



"""
Плюсы:
Фабрика гарантирует совместимость всех компонентов. 
Код визуально стал проще, легче понять, что именно происходит
Хорошо расширяется

Снова вспомним SOLID, наш код главным образом реализует:
- Одна единственная ответственность у каждого класса/функции
- Открыт к расширению. Расширяется легко и очевидно
- Не зависим от конкретных классов, зависим от абстракции.
"""