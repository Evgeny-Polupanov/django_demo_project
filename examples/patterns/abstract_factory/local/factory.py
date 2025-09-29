from examples.patterns.abstract_factory.base import BlobStore, EventBus, InfraFactory, UrlSigner
from examples.patterns.abstract_factory.local.bus import InMemoryEventBus
from examples.patterns.abstract_factory.local.signer import NoopUrlSigner
from examples.patterns.abstract_factory.local.store import DiskBlobStore


class LocalInfraFactory(InfraFactory):
    def create_blob_store(self) -> BlobStore: return DiskBlobStore()
    def create_url_signer(self) -> UrlSigner: return NoopUrlSigner()
    def create_event_bus(self) -> EventBus:   return InMemoryEventBus()
