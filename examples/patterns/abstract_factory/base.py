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

class InfraFactory(ABC):
    @abstractmethod
    def create_blob_store(self) -> BlobStore: ...
    @abstractmethod
    def create_url_signer(self) -> UrlSigner: ...
    @abstractmethod
    def create_event_bus(self) -> EventBus: ...
