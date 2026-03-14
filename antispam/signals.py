import logging

from django.contrib.auth import get_user_model
from django.dispatch import Signal, receiver


logger = logging.getLogger(__name__)

rating_changed = Signal()

@receiver(rating_changed)
def check_user_rating(sender, user_id, **kwargs):
    user = get_user_model().objects.get(id=user_id)
    if user.is_banned:
        return
    if user.antispam_rating == 0:
        user.is_banned = True
        user.save()
        logger.info("User with an ID %s is banned", user_id)
