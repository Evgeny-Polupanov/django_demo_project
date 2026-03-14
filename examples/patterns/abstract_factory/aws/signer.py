from examples.patterns.abstract_factory.base import UrlSigner


class S3UrlSigner(UrlSigner):
    def sign(self, uri: str) -> str:
        return f"https://s3.aws/{uri}?sig=aws"
