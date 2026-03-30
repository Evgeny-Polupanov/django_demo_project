import logging

from django.dispatch import Signal, receiver


logger = logging.getLogger(__name__)

post_created = Signal()

@receiver(post_created)
def log_post_created(sender, user_id, **kwargs):
    logger.info("User with ID %s created a post", user_id)
