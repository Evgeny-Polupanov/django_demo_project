from abc import ABC, abstractmethod

from django.contrib.auth import get_user_model

from antispam.handlers import AntispamHandler
from antispam.tasks import antispam_full_check
from posts.models import ImagePost, PollPost, Post, TextPost, VideoPost

User = get_user_model()


class PostFactory(ABC):
    @abstractmethod
    def create_post(self, author: User, validated_data: dict) -> Post | None:
        pass

    @abstractmethod
    def get_post_type(self) -> str:
        pass

    @abstractmethod
    def get_data_keys(self) -> list[str]:
        pass

    @staticmethod
    def check_antispam(author: User, text: str | None) -> bool:
        if text is None:
            return True
        is_valid = AntispamHandler().handle_fast_checks(author.id, text)
        if not is_valid:
            antispam_full_check.delay(author.id)
            return False
        return True


class TextPostFactory(PostFactory):
    def create_post(self, author, validated_data: dict) -> TextPost | None:
        post = TextPost(author=author, **validated_data)
        if post.validate_content() and PostFactory.check_antispam(author, validated_data.get("text_content")):
            return post
        return None

    def get_post_type(self) -> str:
        return "text"

    @staticmethod
    def create_batch(num_posts: int, author: User):
        factory = TextPostFactory()
        posts = []
        for i in range(num_posts):
            post = factory.create_post(author, {"text_content": i})
            posts.append(post)

    def get_data_keys(self) -> list[str]:
        return ["text_content"]


class ImagePostFactory(PostFactory):
    def create_post(self, author, validated_data: dict) -> Post | None:
        post = ImagePost(author=author, **validated_data)
        if post.validate_content() and PostFactory.check_antispam(author, validated_data.get("caption")):
            return post
        return None

    def get_post_type(self) -> str:
        return "image"

    def get_data_keys(self) -> list[str]:
        return ["image", "caption"]


class VideoPostFactory(PostFactory):
    def create_post(self, author, validated_data: dict) -> Post | None:
        post = VideoPost(author=author, **validated_data)
        if post.validate_content():
            return post
        return None

    def get_post_type(self) -> str:
        return "video"

    def get_data_keys(self) -> list[str]:
        return ["video_url", "thumbnail", "duration"]


class PollPostFactory(PostFactory):
    def create_post(self, author, validated_data: dict) -> Post | None:
        post = PollPost(author=author, **validated_data)
        if post.validate_content() and PostFactory.check_antispam(author, validated_data.get("question")):
            return post
        return None

    def get_post_type(self) -> str:
        return "poll"

    def get_data_keys(self) -> list[str]:
        return ["question", "options", "expires_at"]


class PostFactoryRegistry:
    _instance = None
    _factories = {}

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def register(self, post_type: str, factory: PostFactory):
        self._factories[post_type] = factory

    def get_factory(self, post_type: str) -> PostFactory:
        if post_type not in self._factories:
            msg = f"Unknown post type: {post_type}"
            raise ValueError(msg)
        return self._factories[post_type]

    def get_available_types(self) -> list[str]:
        return list(self._factories.keys())


registry = PostFactoryRegistry()
registry.register("text", TextPostFactory())
registry.register("image", ImagePostFactory())
registry.register("video", VideoPostFactory())
registry.register("poll", PollPostFactory())
