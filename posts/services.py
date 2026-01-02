from collections import defaultdict
from collections.abc import Callable
from enum import Enum
from typing import TYPE_CHECKING

from django.contrib.auth import get_user_model
from django.db import models
from django.db.models import Q, QuerySet
from django.http import HttpRequest

from friends.models import Friendship

if TYPE_CHECKING:
    from posts.feed_strategies import FeedSortingStrategy
from posts.models import Post, Reaction, ReactionConnection
from posts.reaction_state import ReactionContext
from users.services import UsersService

User = get_user_model()


class PostsEventBus:
    def __init__(self):
        """Initialising an EventBus for posts."""
        self.subscribers: dict[str, list[Callable]] = defaultdict(list)

    def subscribe(self, event_type: str, callback: Callable):
        """Subscribe to an event type."""
        self.subscribers[event_type].append(callback)

    def publish(self, event_type: str, data=None):
        """Publish an event to all subscribers."""
        if event_type in self.subscribers:
            for callback in self.subscribers[event_type]:
                callback(data)


class CreatePostService:
    def __init__(self, event_bus: PostsEventBus):
        """Initialising a post creation service."""
        self.event_bus = event_bus

    def send_notification(self, user_id, content):
        self.event_bus.publish("post_created", (user_id, content))


class VisibilityError(Exception):
    pass


class ReactionService:
    def __init__(self, user: User):
        self.user = user

    def _is_visible(self, post: Post):
        if post.author == self.user:
            return True
        if post.visibility == Post.VisibilityTypes.PUBLIC:
            return True
        if post.visibility == Post.VisibilityTypes.FRIENDS:
            return Friendship.objects.filter(
                (models.Q(from_user=self.user) & models.Q(to_user=post.author))
                | (models.Q(from_user=post.author) & models.Q(to_user=self.user)),
                status=Friendship.StatusChoices.ACCEPTED,
            ).exists()
        return False

    def _validate_visibility(self, post: Post):
        is_visible = self._is_visible(post)
        if not is_visible:
            raise VisibilityError

    def toggle_reaction(self, post: Post, reaction: Reaction):
        self._validate_visibility(post)

        reaction_context = ReactionContext(self.user, post, reaction)
        return reaction_context.toggle_reaction(reaction.pk)

    @staticmethod
    def get_reactions_by_post_ids(ids: list[int]) -> dict[int, list[dict[str, int]]]:
        reaction_connections = ReactionConnection.objects.filter(post__in=ids)
        reaction_connections_dict = {}
        for post_id in ids:
            reaction_connections_dict[post_id] = []
            for rc in reaction_connections:
                if rc.post_id == post_id:
                    rc_item = next(
                        (item for item in reaction_connections_dict[post_id] if item["reaction_id"] == rc.reaction_id),
                        None,
                    )
                    if rc_item:
                        rc_item["count"] += 1
                    else:
                        reaction_connections_dict[post_id].append(
                            {
                                "reaction_id": rc.reaction_id,
                                "count": 1,
                            }
                        )
        return reaction_connections_dict


class NewsFeedService:
    class FeedTypes(Enum):
        ONLY_FRIENDS = "only_friends"
        MOST_POPULAR = "most_popular"

    def __init__(self, user: User, request: HttpRequest, queryset: QuerySet[Post]):
        self.user = user
        self.request = request
        self.queryset = queryset

    @staticmethod
    def get_friends_ids_by_user(user: User) -> list[int]:
        if user.is_anonymous:
            return []
        friendships = Friendship.objects.filter(
            Q(from_user=user) | Q(to_user=user), status=Friendship.StatusChoices.ACCEPTED
        )
        friends_ids = []
        for friendship in friendships:
            if friendship.from_user.id == user.id:
                friends_ids.append(friendship.to_user_id)
            else:
                friends_ids.append(friendship.from_user_id)
        return friends_ids

    def get_visible_posts(self) -> QuerySet[Post] | None:
        queryset = self.queryset

        author = self.request.GET.getlist("author", None)
        if author:
            queryset = queryset.filter(author__in=author)

        tag = self.request.GET.getlist("tag", None)
        if tag:
            queryset = queryset.filter(tags__in=tag)

        if self.user.is_anonymous:
            return queryset.filter(visibility=Post.VisibilityTypes.PUBLIC, status=Post.Statuses.CHECKED)

        friends_ids = NewsFeedService.get_friends_ids_by_user(self.user)

        return queryset.filter(
            Q(author=self.user)
            | Q(visibility=Post.VisibilityTypes.PUBLIC)
            | Q(visibility=Post.VisibilityTypes.FRIENDS, author__in=friends_ids),
            status=Post.Statuses.CHECKED,
        )

    def get_posts(self, base_queryset: QuerySet[Post], strategy: "FeedSortingStrategy") -> QuerySet[Post]:
        return strategy.get_queryset(self.user, base_queryset)


bus = PostsEventBus()
create_post_service = CreatePostService(bus)
users_service = UsersService()
bus.subscribe("post_created", users_service.show_notification)
