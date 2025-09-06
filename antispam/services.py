import re
from datetime import timedelta

from django.utils import timezone

from posts.models import Post


class CheckMessageService:
    WEIGHT = 1

    def __init__(self, message: str):
        """Why do I need a docstring in __init__?"""
        self.message = message

    def run_check(self) -> bool:
        pass


class CheckFullContextService:
    model = Post

    WEIGHT = 1

    def __init__(self, user):
        """The IDE keeps telling me to add docstrings to __init__."""
        self.user = user

    def run_check(self) -> bool:
        pass


class CheckBlacklistService(CheckMessageService):
    BLACKLIST = {
        "заработок",
        "крипта",
        "халява",
        "выигрыш",
    }

    def run_check(self) -> bool:
        words = self.message.split()
        for word in words:  # noqa: SIM110
            if word.lower() in self.BLACKLIST:
                return False
        return True


class CheckRateLimitService(CheckFullContextService):
    RATE_LIMIT: int = 5
    PERIOD: timedelta = timedelta(minutes=1)

    def run_check(self):
        count = self.model.objects.filter(author=self.user, created_at__gte=timezone.now() - self.PERIOD).count()
        return count <= self.RATE_LIMIT


class CheckMessagesSimilarityService(CheckFullContextService):
    def run_check(self):
        pass


class CheckMessagesHiddenBlacklistWordsService(CheckFullContextService):
    def run_check(self):
        pass


class CheckMessagesContainingURLsService(CheckFullContextService):
    url_regex =\
        r"^https?:\/\/(?:www\.)?[-a-zA-Z0-9@:%._\+~#=]{1,256}\.[a-zA-Z0-9()]{1,6}\b(?:[-a-zA-Z0-9()@:%_+\.~#?&//=]*)$"

    def run_check(self):
        entities = self.model.objects.filter(author=self.user)
        for entity in entities:  # noqa: SIM110
            if re.match(self.url_regex, entity.content):
                return False
        return True
