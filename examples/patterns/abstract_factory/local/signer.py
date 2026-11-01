from examples.patterns.abstract_factory.base import UrlSigner


class NoopUrlSigner(UrlSigner):
    def sign(self, uri: str) -> str:
        return f"http://localhost/{uri}"
