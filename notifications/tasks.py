import logging
from datetime import timedelta

from celery import shared_task
from django.utils import timezone

from celery_application import CeleryQueues, app
from notifications.models import Notification


MAX_NOTIFICATIONS_AGE_DAYS = 30

logger = logging.getLogger(__name__)


@shared_task(
    queue=CeleryQueues.notifications,
    time_limit=300,
    soft_time_limit=200,
    bind=True,
    autoretry_for=(TypeError,),
    max_retries=5,
    retry_backoff=True,
    retry_backoff_max=700,
    retry_jitter=False,
)
def clean_old_notifications(self):
    """Удаляет уведомления старше 30 дней."""
    days_ago = timezone.now() - timedelta(days=MAX_NOTIFICATIONS_AGE_DAYS)
    old_notifications = Notification.objects.filter(created_at__lt=days_ago)
    count = old_notifications.count()
    logger.info("Deleted %s old notifications.", count)
    logger.info(self)
    old_notifications.delete()
    return f"Deleted {count} old notifications."

@app.task
def delete_all_notifications(user_id):
    """Delete all notifications for a user."""
    notifications = Notification.objects.filter(user=user_id)
    notifications.delete()
