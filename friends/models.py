from django.db import models

from users.models import CustomUser


class Friendship(models.Model):
    """Model for friendship relationships with status support."""

    class StatusChoices(models.TextChoices):
        PENDING = "pending"
        ACCEPTED = "accepted"
        REJECTED = "rejected"

    from_user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name="sent_friendships")
    to_user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name="received_friendships")
    status = models.CharField(max_length=10, choices=StatusChoices, default=StatusChoices.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("from_user", "to_user")
        verbose_name = "friendship"
        verbose_name_plural = "friendships"

    def __str__(self):
        return f"{self.from_user} -> {self.to_user} ({self.status})"
