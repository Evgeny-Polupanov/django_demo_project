from urllib.parse import urlparse

from django.contrib.auth import get_user_model
from django.db import models
from videoembed import Embedder

from antispam.handlers import AntispamHandler
from antispam.tasks import antispam_full_check
from users.models import CustomUser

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


class PostsManager(models.Manager):
    def get_all_posts(self):
        return TextPost.objects.all().union(
            ImagePost.objects.all(),
            VideoPost.objects.all(),
            PollPost.objects.all(),
            all=True
        ).filter(deleted_at=None).order_by("-created_at")


class AllPostsManager(models.Manager):
    def get_all_posts(self):
        return (
            TextPost.objects.all()
            .union(ImagePost.objects.all(), VideoPost.objects.all(), PollPost.objects.all(), all=True)
            .order_by("-created_at")
        )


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
    author = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name="posts")
    tags = models.ManyToManyField(Tag, related_name="posts", blank=True)
    status = models.CharField(choices=Statuses, default=Statuses.NEW)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(null=True, blank=True)

    objects = PostsManager()
    all_objects = AllPostsManager()

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "post"
        verbose_name_plural = "posts"
        abstract = True

    def __str__(self):
        return f"Post by {self.author} at {self.created_at}"

    def validate_content(self, user: User | None = None):
        raise NotImplementedError("Subclasses must implement validate_content")

    def get_display_content(self):
        raise NotImplementedError("Subclasses must implement get_display_content")

    def clean(self):
        self.validate_content()


class TextPost(Post):
    MAX_LENGTH = 5000

    text_content = models.TextField()

    def validate_content(self, user):
        is_valid = AntispamHandler().handle_fast_checks(user.id, self.text_content)
        if not is_valid:
            antispam_full_check.delay(user.id)
            return False
        return 0 < len(self.text_content) <= self.MAX_LENGTH

    def get_display_content(self):
        return self.text_content


class ImagePost(Post):
    image = models.ImageField()
    caption = models.TextField(blank=True)

    def validate_content(self, user):
        is_valid = AntispamHandler().handle_fast_checks(user.id, self.caption)
        if not is_valid:
            antispam_full_check.delay(user.id)
            return False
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
            print(f"Error parsing video url: {e}")
            return False

    def get_display_content(self):
        embedder = Embedder()
        video = embedder(self.video_url)
        return video.embed_code


class PollPost(Post):
    question = models.CharField(max_length=200)
    options = models.JSONField(default=list)
    expires_at = models.DateTimeField(blank=True)

    MIN_OPTIONS = 2
    MAX_OPTIONS = 10

    def validate_content(self, user):
        is_valid = AntispamHandler().handle_fast_checks(user.id, self.question)
        if not is_valid:
            antispam_full_check.delay(user.id)
            return False
        return self.MIN_OPTIONS <= len(self.options) <= self.MAX_OPTIONS

    def get_display_content(self):
        return {
            "question": self.question,
            "options": self.options,
        }


class ReactionConnection(models.Model):
    """Модель связи реакции с постом."""

    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name="reactions")
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="reactions")
    reaction = models.ForeignKey(Reaction, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "reaction_connection"
        verbose_name_plural = "reaction_connections"
        unique_together = ("post", "user")

    def __str__(self):
        return f"Reaction connection by {self.user} to {self.post}"
