from examples.patterns.abstract_factory.base import UrlSigner


class YandexUrlSigner(UrlSigner):
    def sign(self, url: str) -> str:
        return f"https://yandex.ru/{url}?sig=yandex"
