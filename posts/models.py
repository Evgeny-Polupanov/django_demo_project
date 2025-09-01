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

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "post"
        verbose_name_plural = "posts"

    def __str__(self):
        return f"Post by {self.author} at {self.created_at}"
