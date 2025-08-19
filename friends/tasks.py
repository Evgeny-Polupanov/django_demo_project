from datetime import timedelta

from celery import shared_task
from django.utils import timezone

from friends.models import Friendship


@shared_task
def delete_old_friend_requests():
    """Delete outdated friend requests."""
    requests = Friendship.objects.filter(
        created_at__lte=timezone.now() - timedelta(days=30), status=Friendship.StatusChoices.PENDING
    )
    requests.delete()
