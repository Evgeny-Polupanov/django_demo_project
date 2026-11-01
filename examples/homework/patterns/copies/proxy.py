import time
from abc import ABC, abstractmethod


class Image(ABC):
    @abstractmethod
    def display(self) -> str:
        pass

    @abstractmethod
    def get_size(self) -> tuple[int, int]:
        pass

    @abstractmethod
    def get_file_size(self) -> int:
        pass


class RealImage(Image):
    def __init__(self, filename: str):
        self.filename = filename
        self._width: int | None = None
        self._height: int | None = None
        self._file_size: int | None = None
        self._loaded = False
        print(f"File with name {self.filename} created, but not yet loaded.")

    def _load_from_disk(self) -> None:
        if self._loaded:
            return
        print(f"Loading file {self.filename}...")
        time.sleep(0.5)

        self._width = 1920
        self._height = 1080
        self._file_size = 2_500_000

        self._loaded = True
        print(f"File {self.filename} loaded.")

    def display(self) -> str:
        self._load_from_disk()
        return f"File {self.filename} displayed in {self._width} x {self._height} pixels."

    def get_size(self) -> tuple[int, int]:
        self._load_from_disk()
        return self._width, self._height

    def get_file_size(self) -> int:
        self._load_from_disk()
        return self._file_size


class ImageProxy(Image):
    def __init__(self, filename: str):
        self.filename = filename
        self._real_image: RealImage | None = None
        self._cached_size: tuple[int, int] | None = None
        self._cached_file_size: int | None = None
        print(f"Created proxy for file {self.filename}.")

    def _get_real_image(self) -> RealImage:
        if self._real_image is None:
            self._real_image = RealImage(self.filename)
        return self._real_image

    def display(self) -> str:
        print(f"Request to display {self.filename}")
        return self._get_real_image().display()

    def get_size(self) -> tuple[int, int]:
        if self._cached_size is None:
            print(f"Getting the image size of {self.filename} (cache is empty).")
            self._cached_size = self._get_real_image().get_size()
        else:
            print(f"Getting the image size of {self.filename} from cache.")
        return self._cached_size

    def get_file_size(self) -> int:
        if self._cached_file_size is None:
            print(f"Getting the file size of {self.filename} (cache is empty).")
            self._cached_file_size = self._get_real_image().get_file_size()
        else:
            print(f"Getting the file size of {self.filename} from cache.")
        return self._cached_file_size


class ProtectedImageProxy(Image):
    def __init__(self, filename: str, user_role: str):
        self.filename = filename
        self.user_role = user_role
        self._real_image: RealImage | None = None
        print(f"Created protected proxy for file {self.filename} with user role {self.user_role}.")

    def _check_access(self) -> bool:
        return self.user_role == "admin"

    def _get_real_image(self) -> RealImage:
        if self._real_image is None:
            self._real_image = RealImage(self.filename)
        return self._real_image

    def display(self) -> str:
        if not self._check_access():
            return f"Permission denied: user role {self.user_role} is not allowed!"
        print(f"Access granted to file {self.filename}.")
        return self._get_real_image().display()

    def get_size(self) -> tuple[int, int]:
        if not self._check_access():
            return f"Permission denied: user role {self.user_role} is not allowed!"
        return self._real_image.get_size()

    def get_file_size(self) -> int:
        if not self._check_access():
            return f"Permission denied: user role {self.user_role} is not allowed!"
        return self._real_image.get_file_size()


class LoggingImageProxy(Image):
    def __init__(self, filename: str, image: Image):
        self.filename = filename
        self._image = image
        self._access_log: list[str] = []
        print(f"Created logging proxy for file {self.filename}.")

    def _log(self, operation: str) -> None:
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {operation} for {self.filename}"
        self._access_log.append(log_entry)
        print(log_entry)

    def display(self) -> str:
        self._log("display")
        return self._image.display()

    def get_size(self) -> tuple[int, int]:
        self._log("get_size")
        return self._image.get_size()

    def get_file_size(self) -> int:
        self._log("get_file_size")
        return self._image.get_file_size()

    def get_access_log(self) -> list[str]:
        return self._access_log.copy()


def main():
    image_proxy = ImageProxy("Photo.jpg")
    size = image_proxy.get_size()
    print(size)
    size = image_proxy.get_size()
    print(size)
    result = image_proxy.display()
    print(result)

    admin_proxy = ProtectedImageProxy("Photo.jpg", "admin")
    user_proxy = ProtectedImageProxy("Photo.jpg", "user")
    result = admin_proxy.display()
    print(result)
    result = user_proxy.display()
    print(result)

    real_image = RealImage("Photo.jpg")
    logging_proxy = LoggingImageProxy("Photo.jpg", real_image)
    logging_proxy.get_size()
    logging_proxy.get_file_size()
    logging_proxy.display()

    for entry in logging_proxy.get_access_log():
        print(entry)

if __name__ == "__main__":
    main()
