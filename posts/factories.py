import logging
import uuid
from abc import ABC, abstractmethod

from django.conf import settings
from django.contrib.auth import get_user_model
from rest_framework.exceptions import ValidationError

from antispam.handlers import AntispamHandler
from antispam.tasks import antispam_full_check
from posts.models import ImagePost, PollPost, Post, TextPost, VideoPost
from posts.tasks import generate_images
from posts.utils import get_post, get_s3_client


User = get_user_model()


class PostFactory(ABC):
    model: Post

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

    def update_post(self, post_id: int, validated_data: dict) -> Post:
        post: Post = get_post(self.get_post_type(), post_id)
        validated_set = set(validated_data.keys())
        supported_keys_set = set(self.get_data_keys())
        if validated_set - supported_keys_set:
            raise ValidationError("Invalid keys are found")
        for field in self.get_data_keys():
            if field in validated_data:
                setattr(post, field, validated_data[field])
        post.full_clean()
        post.save()
        return post


class TextPostFactory(PostFactory):
    model = TextPost

    def create_post(self, author, validated_data: dict) -> TextPost | None:
        post = self.build(author, validated_data)
        if post.validate_content() and PostFactory.check_antispam(author, validated_data.get("text_content")):
            post.full_clean()
            post.save()
            return post
        return None

    def get_post_type(self) -> str:
        return "text"

    def build(self, author: User, validated_data: dict) -> TextPost:
        return self.model(author=author, **validated_data)

    def get_data_keys(self) -> list[str]:
        return ["text_content"]


class ImagePostFactory(PostFactory):
    model = ImagePost

    def create_post(self, author, validated_data: dict) -> Post | None:
        image = validated_data.pop("image")
        limit = 10 * 1024 * 1024
        is_fit = image.size <= limit
        proper_formats = {".jpg", ".png", ".gif"}
        is_format = False
        for f in proper_formats:
            if image.name.endswith(f):
                is_format = True
        if not (is_fit and is_format):
            return None

        print(settings.AWS_STORAGE_BUCKET_NAME)

        image_key = f"{uuid.uuid4()}/image.{image.name.split('.')[-1]}"
        s3 = get_s3_client()
        s3.upload_fileobj(
            image,
            settings.AWS_STORAGE_BUCKET_NAME,
            image_key,
            ExtraArgs={
                "ContentType": image.content_type,
            },
        )

        post = self.model(author=author, **validated_data, image=image_key)
        if post.validate_content() and PostFactory.check_antispam(author, validated_data.get("caption")):
            post.full_clean()
            post.save()

            # Валидация данных (формат, размер)
            # Сохранение картинки в S3
            # Вызов генерации копий картинок
            logging.info(f"{settings.CELERY_BROKER_URL}, {settings.CELERY_RESULT_BACKEND}")
            generate_images.delay(image_key)
            logging.info("Post post saved")

            return post
        return None

    def get_post_type(self) -> str:
        return "image"

    def get_data_keys(self) -> list[str]:
        return ["image", "caption"]


class VideoPostFactory(PostFactory):
    model = VideoPost

    def create_post(self, author, validated_data: dict) -> Post | None:
        post = self.model(author=author, **validated_data)
        if post.validate_content():
            post.full_clean()
            post.save()
            return post
        return None

    def get_post_type(self) -> str:
        return "video"

    def get_data_keys(self) -> list[str]:
        return ["video_url", "thumbnail", "duration"]


class PollPostFactory(PostFactory):
    model = PollPost

    def create_post(self, author, validated_data: dict) -> Post | None:
        post = self.model(author=author, **validated_data)
        if post.validate_content() and PostFactory.check_antispam(author, validated_data.get("question")):
            post.full_clean()
            post.save()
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
