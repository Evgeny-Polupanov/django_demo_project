from examples.homework.patterns.copies.abstract_factory.base import BlobStore, EventBus, File, InfraFactory, UrlSigner
from examples.homework.patterns.copies.abstract_factory.yandex.factory import YandexInfraFactory


def get_infra(env: str) -> InfraFactory:
    match env:
        case "yandex":
            return YandexInfraFactory()
        case _:
            raise ValueError(f"Unsupported environment: {env}")


class AvatarService:
    def __init__(self, infra: InfraFactory):
        self.store: BlobStore = infra.create_blob_store()
        self.signer: UrlSigner = infra.create_url_signer()
        self.bus: EventBus = infra.create_event_bus()

    def upload_avatar(self, user_id: int, file: File) -> str:
        uri = self.store.upload(file)
        url = self.signer.sign(uri)
        self.bus.publish("user.avatar.updated", {"user_id": user_id, "url": url})
        return url


service = AvatarService(get_infra("yandex"))
service.upload_avatar(user_id=1, file=File("avatar.png", b"..."))
