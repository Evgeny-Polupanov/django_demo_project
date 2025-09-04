from celery import shared_task

from celery_application import CeleryQueues


@shared_task(
    queue=CeleryQueues.antispam,
)
def check_for_antispam():
    pass