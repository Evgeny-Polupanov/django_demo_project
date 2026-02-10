from abc import ABC, abstractmethod

from django.contrib.auth import get_user_model
from django.db.models import QuerySet
from django.db.models.aggregates import Count

from posts.models import Post
from posts.services import NewsFeedService

User = get_user_model()


class FeedSortingStrategy(ABC):
    @abstractmethod
    def get_queryset(self, user: User, base_posts: dict) -> list[Post]:
        pass


class OnlyFriendsStrategy(FeedSortingStrategy):
    def get_queryset(self, user: User, base_posts: dict) -> list[Post]:
        friends_ids = NewsFeedService.get_friends_ids_by_user(user=user)
        posts = []
        for post_queryset in base_posts.values():
            posts += list(post_queryset.filter(author__in=friends_ids))
        return sorted(posts, key=lambda p: p.created_at, reverse=True)


class MostPopularStrategy(FeedSortingStrategy):
    def get_queryset(self, user: User, base_posts: dict) -> list[Post]:
        posts = []
        for post_queryset in base_posts.values():
            posts += list(post_queryset.annotate(reactions_count=Count("reactions")))
        return sorted(posts, key=lambda p: p.reactions_count, reverse=True)
