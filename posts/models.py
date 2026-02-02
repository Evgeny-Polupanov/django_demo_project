from django.db import models
from django.utils.translation import gettext_lazy as _

from users.models import CustomUser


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
    def get_queryset(self):
        return super().get_queryset().filter(deleted_at=None)


class AllPostsManager(models.Manager):
    pass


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
    content = models.TextField(_("content"))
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

    def __str__(self):
        return f"Post by {self.author} at {self.created_at}"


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
