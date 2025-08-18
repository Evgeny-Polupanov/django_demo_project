from celery import Celery

from project import settings

app = Celery("project", broker=settings.CELERY_BROKER_URL, backend=settings.CELERY_RESULT_BACKEND)
