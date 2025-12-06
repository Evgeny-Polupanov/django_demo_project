from examples.homework.patterns.copies.abstract_factory.base import BlobStore, EventBus, InfraFactory, UrlSigner
from examples.homework.patterns.copies.abstract_factory.yandex.bus import YandexBus
from examples.homework.patterns.copies.abstract_factory.yandex.signer import YandexUrlSigner
from examples.homework.patterns.copies.abstract_factory.yandex.store import YandexStore


class YandexInfraFactory(InfraFactory):
    def create_blob_store(self) -> BlobStore:
        return YandexStore()

    def create_url_signer(self) -> UrlSigner:
        return YandexUrlSigner()

    def create_event_bus(self) -> EventBus:
        return YandexBus()
