import logging

from antispam.handlers import AntispamHandler
from celery_application import CeleryQueues, app

logger = logging.getLogger(__name__)


@app.task(queue=CeleryQueues.antispam)
def antispam_full_check(user_id: int):
    """A task for fully checking spam in all of user's posts."""
    logger.info("Running full antispam check for user %s", user_id)
    AntispamHandler().handle_full_checks(user_id)
    logger.info("Completed antispam check for user %s", user_id)
