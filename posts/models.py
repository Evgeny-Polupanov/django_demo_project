import logging
from urllib.parse import urlparse

from django.contrib.auth import get_user_model
from django.db import models

from users.models import CustomUser

logger = logging.getLogger(__name__)

User = get_user_model()


class Tag(models.Model):
    """Модель тегов для постов."""

    tag = models.CharField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "tag"
        verbose_name_plural = "tags"

    def __str__(self):
        return self.tag


class Reaction(models.Model):
    """Модель реакции на пост."""

    emoji = models.CharField(max_length=10, unique=True)

    class Meta:
        verbose_name = "reaction"
        verbose_name_plural = "reactions"

    def __str__(self):
        return self.emoji


class Post(models.Model):
    """Модель для постов в мини-соцсети."""

    class VisibilityTypes(models.TextChoices):
        PUBLIC = "PUBLIC"
        PRIVATE = "PRIVATE"
        FRIENDS = "FRIENDS"

    class Statuses(models.TextChoices):
        NEW = "NEW"
        CHECKED = "CHECKED"
        BLOCKED = "BLOCKED"

    visibility = models.CharField(choices=VisibilityTypes, default=VisibilityTypes.PUBLIC)
    author = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name="%(class)s_posts")
    tags = models.ManyToManyField(Tag, related_name="%(class)s_posts", blank=True)
    status = models.CharField(choices=Statuses, default=Statuses.NEW)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "post"
        verbose_name_plural = "posts"
        abstract = True

    def __str__(self):
        return f"Post by {self.author} at {self.created_at}"

    def validate_content(self):
        raise NotImplementedError("Subclasses must implement validate_content")

    def get_display_content(self):
        raise NotImplementedError("Subclasses must implement get_display_content")

    def clean(self):
        self.validate_content()


class TextPost(Post):
    MAX_LENGTH = 5000

    text_content = models.TextField()

    class Meta:
        verbose_name_plural = "Text posts"

    def validate_content(self):
        return 0 < len(self.text_content) <= self.MAX_LENGTH

    def get_display_content(self):
        return self.text_content


class ImagePost(Post):
    image = models.ImageField()
    caption = models.TextField(blank=True)

    class Meta:
        verbose_name_plural = "Image posts"

    def validate_content(self):
        is_fit = self.image.size <= 10 * 1024 * 1024
        proper_formats = {".jpg", ".png", ".gif"}
        is_format = False
        for f in proper_formats:
            if self.image.name.endswith(f):
                is_format = True
        return is_fit and is_format

    def get_display_content(self):
        return {
            "url": self.image.url,
            "caption": self.caption,
        }


class VideoPost(Post):
    video_url = models.URLField()
    thumbnail = models.ImageField(blank=True, null=True)
    duration = models.PositiveIntegerField(default=0, blank=True)

    class Meta:
        verbose_name_plural = "Video posts"

    def validate_content(self):
        video_domains = {
            "youtube.com",
            "youtu.be",
            "vimeo.com",
            "dailymotion.com",
            "twitch.tv",
            "netflix.com",
            "hulu.com",
            "amazon.com",
            "microsoftstream.com",
            "wistia.com",
            "vidyard.com",
        }
        try:
            parsed_url = urlparse(self.video_url)
            hostname = parsed_url.hostname
            if hostname:
                if hostname in video_domains:
                    return True
                for domain in video_domains:
                    if hostname.endswith(f".{domain}"):
                        return True
            else:
                return False
        except Exception as e:
            logger.exception("Error parsing video url: %s", e)
            return False

    def get_display_content(self):
        return self.video_url


class PollPost(Post):
    question = models.CharField(max_length=200)
    options = models.JSONField(default=list)
    expires_at = models.DateTimeField(null=True, blank=True)

    MIN_OPTIONS = 2
    MAX_OPTIONS = 10

    class Meta:
        verbose_name_plural = "Poll posts"

    def validate_content(self):
        return self.MIN_OPTIONS <= len(self.options) <= self.MAX_OPTIONS

    def get_display_content(self):
        return {
            "question": self.question,
            "options": self.options,
        }


class ReactionConnection(models.Model):
    """Модель связи реакции с постом."""

    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name="reactions")
    post_id = models.PositiveIntegerField()
    post_type = models.CharField(max_length=20)
    reaction = models.ForeignKey(Reaction, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "reaction_connection"
        verbose_name_plural = "reaction_connections"
        unique_together = ("post_id", "post_type", "user")

    def __str__(self):
        return f"Reaction connection by {self.user} to {self.post_id}"


def get_all_posts(include_deleted=False) -> dict:
    if include_deleted:
        all_posts = {
            "text": TextPost.objects.select_related("author").all(),
            "image": ImagePost.objects.select_related("author").all(),
            "video": VideoPost.objects.select_related("author").all(),
            "poll": PollPost.objects.select_related("author").all(),
        }
    else:
        all_posts = {
            "text": TextPost.objects.select_related("author").filter(deleted_at=None),
            "image": ImagePost.objects.select_related("author").filter(deleted_at=None),
            "video": VideoPost.objects.select_related("author").filter(deleted_at=None),
            "poll": PollPost.objects.select_related("author").filter(deleted_at=None),
        }
    return {key: value.order_by("-created_at") for (key, value) in all_posts.items()}


POST_TYPE_MAP = {
    "text": TextPost,
    "image": ImagePost,
    "video": VideoPost,
    "poll": PollPost,
}

def get_post_model(post_type: str):
    return POST_TYPE_MAP.get(post_type)


def get_post_type(post: Post):
    for post_type, model in POST_TYPE_MAP.items():
        if isinstance(post, model):
            return post_type
    return None
