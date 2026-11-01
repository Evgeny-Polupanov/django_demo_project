from __future__ import annotations

from examples.patterns.abstract_factory.base import BlobStore, EventBus, File, InfraFactory, UrlSigner
from examples.patterns.abstract_factory.utils import get_infra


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
