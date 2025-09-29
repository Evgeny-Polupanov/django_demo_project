from examples.patterns.abstract_factory.aws.bus import SnsEventBus
from examples.patterns.abstract_factory.aws.signer import S3UrlSigner
from examples.patterns.abstract_factory.aws.store import S3BlobStore
from examples.patterns.abstract_factory.base import BlobStore, EventBus, InfraFactory, UrlSigner


class AwsInfraFactory(InfraFactory):
    def create_blob_store(self) -> BlobStore: return S3BlobStore()
    def create_url_signer(self) -> UrlSigner: return S3UrlSigner()
    def create_event_bus(self) -> EventBus:   return SnsEventBus()
