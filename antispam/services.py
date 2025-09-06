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
        self.objects = self.model.objects.filter(author=user)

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
        count = self.objects.filter(created_at__gte=timezone.now() - self.PERIOD).count()
        return count <= self.RATE_LIMIT


class CheckMessagesSimilarityService(CheckFullContextService):
    def jaccard_similarity(self, text1: str, text2: str) -> bool:
        set1 = set(text1.lower().split())
        set2 = set(text2.lower().split())

        intersection = set1.intersection(set2)
        union = set1.union(set2)

        similarity = len(intersection) / len(union) if union else 0
        threshold = 0.3

        return similarity > threshold

    def run_check(self):
        entities = self.objects
        is_valid = True
        blocked_entities = []
        for entity in entities:
            other_entities = entities.exclude(id=entity.id)
            for other_entity in other_entities:
                if self.jaccard_similarity(entity.content, other_entity.content):
                    if entity.status != self.model.Statuses.BLOCKED:
                        entity.status = self.model.Statuses.BLOCKED
                        blocked_entities.append(entity)
                    is_valid = False
        entities.bulk_update(blocked_entities, fields=["status"])
        return is_valid


class CheckMessagesHiddenBlacklistWordsService(CheckFullContextService):
    WEIGHT = 2

    def normalize_masked_text(self, text: str) -> str:
        substitutions = {
            "@": "a",
            "4": "a",
            "3": "e",
            "1": "i",
            "!": "i",
            "0": "o",
            "5": "s",
            "7": "t",
            "$": "s",
            "8": "b",
        }
        normalized = text.lower()
        for char, replacement in substitutions.items():
            normalized = normalized.replace(char, replacement)

        return normalized

    def run_check(self):
        entities = self.objects
        is_valid = True
        blocked_entities = []
        for entity in entities:
            normalized = self.normalize_masked_text(entity.content)
            if any(word in normalized for word in CheckBlacklistService.BLACKLIST):
                if entity.status != self.model.Statuses.BLOCKED:
                    entity.status = self.model.Statuses.BLOCKED
                    blocked_entities.append(entity)
                is_valid = False
        entities.bulk_update(blocked_entities, fields=["status"])
        return is_valid


class CheckMessagesContainingURLsService(CheckFullContextService):
    url_regex =\
        r"^https?:\/\/(?:www\.)?[-a-zA-Z0-9@:%._\+~#=]{1,256}\.[a-zA-Z0-9()]{1,6}\b(?:[-a-zA-Z0-9()@:%_+\.~#?&//=]*)$"

    def run_check(self):
        entities = self.objects
        is_valid = True
        blocked_entities = []
        for entity in entities:
            if re.match(self.url_regex, entity.content) is not None:
                if entity.status != self.model.Statuses.BLOCKED:
                    entity.status = self.model.Statuses.BLOCKED
                    blocked_entities.append(entity)
                is_valid = False
        entities.bulk_update(blocked_entities, fields=["status"])
        return is_valid
