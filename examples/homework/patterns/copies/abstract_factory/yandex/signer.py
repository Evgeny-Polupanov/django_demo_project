from examples.homework.patterns.copies.abstract_factory.base import UrlSigner


class YandexUrlSigner(UrlSigner):
    def sign(self, uri: str) -> str:
        return f"https://yandex.ru/{uri}?sig=yandex"
