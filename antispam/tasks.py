from antispam.handlers import AntispamHandler
from celery_application import CeleryQueues, app


@app.task(queue=CeleryQueues.antispam)
def antispam_full_check(user_id: int):
    """A task for fully checking spam in all of user's posts."""
    AntispamHandler().handle_full_checks(user_id)
