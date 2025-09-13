from django.contrib.auth import get_user_model

from antispam.services import (
    CheckBlacklistService,
    CheckMessagesContainingURLsService,
    CheckMessagesHiddenBlacklistWordsService,
    CheckMessagesSimilarityService,
    CheckRateLimitService,
)
from antispam.signals import rating_changed
from posts.signals import post_created


class AntispamError(Exception):
    pass


class AntispamHandler:
    fast_message_checkers = [
        CheckBlacklistService,
    ]
    fast_full_context_checkers = [
        CheckRateLimitService,
    ]

    full_messages_checkers = [
        CheckMessagesSimilarityService,
        CheckMessagesHiddenBlacklistWordsService,
        CheckMessagesContainingURLsService,
    ]

    def get_rating(self, checker):
        result = checker.run_check()
        if result:
            return 0
        return 1 * checker.WEIGHT

    def handle_fast_checks(self, user_id: int, message: str | None) -> bool:
        user = get_user_model().objects.get(id=user_id)
        current_rating: int = user.antispam_rating
        rating_subtract = 0
        if message is not None:
            for checker in self.fast_message_checkers:
                checker_instance = checker(message)
                rating_subtract += self.get_rating(checker_instance)
        for checker in self.fast_full_context_checkers:
            checker_instance = checker(user)
            rating_subtract += self.get_rating(checker_instance)
        current_rating -= rating_subtract
        current_rating = max(current_rating, 0)
        user.antispam_rating = current_rating
        user.save()
        rating_changed.send(sender=self.__class__, user_id=user_id)
        if rating_subtract == 0:
            post_created.send(sender=self.__class__, user_id=user_id)
        return rating_subtract == 0

    def handle_full_checks(self, user_id: int):
        user = get_user_model().objects.get(id=user_id)
        current_rating: int = user.antispam_rating
        rating_subtract = 0
        for checker in self.full_messages_checkers:
            checker_instance = checker(user)
            rating_subtract += self.get_rating(checker_instance)
        current_rating -= rating_subtract
        current_rating = max(current_rating, 0)
        user.antispam_rating = current_rating
        user.save()
        rating_changed.send(sender=self.__class__, user_id=user_id)
        return rating_subtract == 0
