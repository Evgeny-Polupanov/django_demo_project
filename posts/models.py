from django.db import models
from django.utils.translation import gettext_lazy as _
from users.models import CustomUser

class Post(models.Model):
    """
    Модель для постов в мини-соцсети.
    """
    author = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='posts')
    content = models.TextField(_('content'))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'post'
        verbose_name_plural = 'posts'

    def __str__(self):
        return f"Post by {self.author} at {self.created_at}"