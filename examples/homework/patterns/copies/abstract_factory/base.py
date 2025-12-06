from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class File:
    name: str
    content: bytes


class BlobStore(ABC):
    @abstractmethod
    def upload(self, file: File) -> str:
        pass


class UrlSigner(ABC):
    @abstractmethod
    def sign(self, uri: str) -> str:
        pass


class EventBus(ABC):
    @abstractmethod
    def publish(self, topic: str, payload: dict) -> None:
        pass


class InfraFactory(ABC):
    @abstractmethod
    def create_blob_store(self) -> BlobStore:
        pass

    @abstractmethod
    def create_url_signer(self) -> UrlSigner:
        pass

    @abstractmethod
    def create_event_bus(self) -> EventBus:
        pass
