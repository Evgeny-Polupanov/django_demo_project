from examples.patterns.abstract_factory.base import BlobStore, File


class DiskBlobStore(BlobStore):
    def upload(self, file: File) -> str:
        print(f"[Disk] save {file.name}")
        return f"file:///var/app/{file.name}"
