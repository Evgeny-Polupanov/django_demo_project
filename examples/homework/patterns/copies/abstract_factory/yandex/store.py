from examples.homework.patterns.copies.abstract_factory.base import BlobStore, File


class YandexStore(BlobStore):
    def upload(self, file: File) -> str:
        print(f"Yandex put {file.name}")
        return f"https://yandex.ru/{file.name}"
