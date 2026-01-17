from abc import ABC, abstractmethod

from posts.models import Post, TextPost, ImagePost, VideoPost


class PostFactory(ABC):
    @abstractmethod
    def create_post(self, author, validated_data: dict) -> Post | None:
        pass

    @abstractmethod
    def get_post_type(self) -> str:
        pass


class TextPostFactory(PostFactory):
    def create_post(self, author, validated_data: dict) -> TextPost | None:
        post = TextPost(author=author, **validated_data)
        if post.validate_content():
            return post
        return None

    def get_post_type(self) -> str:
        return "text"


class ImagePostFactory(PostFactory):
    def create_post(self, author, validated_data: dict) -> Post | None:
        post = ImagePost(author=author, **validated_data)
        if post.validate_content():
            return post
        return None

    def get_post_type(self) -> str:
        return "image"


class VideoPostFactory(PostFactory):
    def create_post(self, author, validated_data: dict) -> Post | None:
        post = VideoPost(author=author, **validated_data)
        if post.validate_content():
            return post
        return None

    def get_post_type(self) -> str:
        return "video"


class PollPostFactory(PostFactory):
    def create_post(self, author, validated_data: dict) -> Post | None:
        post = Post(author=author, **validated_data)
        if post.validate_content():
            return post
        return None

    def get_post_type(self) -> str:
        return "poll"
