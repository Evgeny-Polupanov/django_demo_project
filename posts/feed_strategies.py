from abc import ABC, abstractmethod

from django.contrib.auth import get_user_model
from django.db.models.aggregates import Count

from posts.models import Post
from posts.services import NewsFeedService, ReactionService

User = get_user_model()


class FeedSortingStrategy(ABC):
    @abstractmethod
    def sort(self, user: User, base_posts: list[Post]) -> list[Post]:
        pass


class OnlyFriendsStrategy(FeedSortingStrategy):
    def sort(self, user: User, base_posts: list[Post]) -> list[Post]:
        friends_ids = NewsFeedService.get_friends_ids_by_user(user=user)
        posts = [post for post in base_posts if post.author.id in friends_ids]
        return sorted(posts, key=lambda p: p.created_at, reverse=True)


class MostPopularStrategy(FeedSortingStrategy):
    def sort(self, user: User, base_posts: list[Post]) -> list[Post]:
        post_ids = [post.id for post in base_posts]
        reactions_dict = ReactionService.get_reactions_by_post_ids(post_ids)

        def popularity_key(post: Post):
            reactions = reactions_dict.get(post.id, [])
            total = sum(r["count"] for r in reactions)
            return total, post.created_at
        return sorted(base_posts, key=popularity_key, reverse=True)
