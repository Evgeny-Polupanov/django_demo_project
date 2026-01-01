from abc import ABC, abstractmethod

from django.contrib.auth import get_user_model
from django.db.models import QuerySet
from django.db.models.aggregates import Count

from posts.models import Post
from posts.services import NewsFeedService

User = get_user_model()


class FeedSortingStrategy(ABC):
    @abstractmethod
    def get_queryset(self, user: User, queryset: QuerySet[Post]) -> QuerySet[Post]:
        pass


class OnlyFriendsStrategy(FeedSortingStrategy):
    def get_queryset(self, user: User, queryset: QuerySet[Post]) -> QuerySet[Post]:
        friends_ids = NewsFeedService.get_friends_ids_by_user(user=user)
        return queryset.filter(author__in=friends_ids).order_by("-created_at")


class MostPopularStrategy(FeedSortingStrategy):
    def get_queryset(self, user: User, queryset: QuerySet[Post]) -> QuerySet[Post]:
        return queryset.annotate(reactions_count=Count("reactions")).order_by("-reactions_count", "-created_at")


class FeedStrategyFactory(ABC):
    pass
