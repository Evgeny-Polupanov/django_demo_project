import os
from datetime import timedelta

from celery import Celery


os.environ.setdefault("DJANGO_SETTINGS_MODULE", "project.settings")

app = Celery("project")


class CeleryQueues:
    default = "celery"
    notifications = "notifications"
    friends = "friends"
    antispam = "antispam"


app.conf.beat_schedule = {
    "clean_old_notifications": {
        "task": "notifications.tasks.clean_old_notifications",
        "schedule": 30.0,
    },
}
app.conf.beat_schedule = {
    "delete_old_friend_requests": {
        "task": "friends.tasks.delete_old_friend_requests",
        "schedule": timedelta(hours=12),
    }
}
app.conf.timezone = "UTC"


app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()  # Ищет файлы tasks.py во всех приложениях, указанных в INSTALLED_APPS.
