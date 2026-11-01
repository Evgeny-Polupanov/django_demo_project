from examples.patterns.abstract_factory.base import BlobStore, File


class S3BlobStore(BlobStore):
    def upload(self, file: File) -> str:
        print(f"[S3] put {file.name}")
        return f"s3://bucket/{file.name}"
