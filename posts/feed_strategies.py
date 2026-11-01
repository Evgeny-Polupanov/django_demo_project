from abc import ABC, abstractmethod

from django.contrib.auth import get_user_model

from posts.models import Post, get_post_type
from posts.services import NewsFeedService, ReactionService
from posts.utils import get_post_reactions_key


User = get_user_model()


class FeedSortingStrategy(ABC):
    @abstractmethod
    def sort(self, user: User, base_posts: list[Post]) -> list[Post]:
        pass


class OnlyFriendsStrategy(FeedSortingStrategy):
    def sort(self, user: User, base_posts: list[Post]) -> list[Post]:
        friends_ids = NewsFeedService.get_friends_ids_by_user(user=user)
        posts = [post for post in base_posts if post.author_id in friends_ids]
        return sorted(posts, key=lambda p: p.created_at, reverse=True)


class MostPopularStrategy(FeedSortingStrategy):
    def sort(self, user: User, base_posts: list[Post]) -> list[Post]:
        post_ids_and_types = [(post.id, get_post_type(post)) for post in base_posts]
        reactions_dict = ReactionService.get_reactions_by_post_ids_and_types(post_ids_and_types)

        def popularity_key(post: Post):
            reactions = reactions_dict.get(get_post_reactions_key(post.id, get_post_type(post)), [])
            total = sum(r["count"] for r in reactions)
            return total, post.created_at

        return sorted(base_posts, key=popularity_key, reverse=True)
