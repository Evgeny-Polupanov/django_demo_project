import logging
from collections import defaultdict
from collections.abc import Callable
from enum import Enum
from typing import TYPE_CHECKING

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.db import models
from django.db.models import Count, Q
from django.forms import model_to_dict
from django.http import HttpRequest
from django.utils import timezone

from friends.models import Friendship
from posts.commands import CommandInvoker, CreatePostCommand, DeletePostCommand, PostCommand, UpdatePostCommand
from posts.factories import PostFactoryRegistry
from posts.utils import get_post, get_post_reactions_key


if TYPE_CHECKING:
    from posts.feed_strategies import FeedSortingStrategy
from posts.models import Post, Reaction, ReactionConnection, get_post_type
from posts.reaction_state import ReactionContext
from users.services import UsersService


User = get_user_model()
logger = logging.getLogger(__name__)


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

    def toggle_reaction(self, post_type: str, post: Post, reaction: Reaction):
        self._validate_visibility(post)

        reaction_context = ReactionContext(self.user, post_type, post, reaction)
        return reaction_context.toggle_reaction(reaction.pk)

    @staticmethod
    def get_reactions_by_post_ids_and_types(ids_with_types: list[tuple[int, str]]) -> dict[str, list[dict[str, int]]]:
        filters = Q()
        for post_id, post_type in ids_with_types:
            filters |= Q(post_id=post_id, post_type=post_type)
        reaction_connections = (
            ReactionConnection.objects.filter(filters)
            .values("post_id", "post_type", "reaction_id")
            .annotate(count=Count("id"))
        )
        reaction_connections_dict = defaultdict(list)
        for rc in reaction_connections:
            dict_key = get_post_reactions_key(rc["post_id"], rc["post_type"])
            reaction_connections_dict[dict_key].append({
                "reaction_id": rc["reaction_id"],
                "count": rc["count"],
            })
        return reaction_connections_dict


class NewsFeedService:
    class FeedTypes(Enum):
        ONLY_FRIENDS = "only_friends"
        MOST_POPULAR = "most_popular"

    def __init__(self, request: HttpRequest, posts: dict):
        self.user = request.user
        self.request = request
        self.posts = posts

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

    def get_visible_posts(self) -> dict:
        posts = self.posts
        for post_type, post_queryset in posts.items():
            visible_posts = post_queryset
            author = self.request.GET.getlist("author", None)
            if author:
                visible_posts = visible_posts.filter(author__in=author)

            tag = self.request.GET.getlist("tag", None)
            if tag:
                visible_posts = visible_posts.filter(tags__in=tag)

            if self.user.is_anonymous:
                posts[post_type] = visible_posts.filter(
                    visibility=Post.VisibilityTypes.PUBLIC, status=Post.Statuses.CHECKED
                )
                continue

            friends_ids = NewsFeedService.get_friends_ids_by_user(self.user)

            posts[post_type] = visible_posts.filter(
                Q(author=self.user)
                | Q(visibility=Post.VisibilityTypes.PUBLIC)
                | Q(visibility=Post.VisibilityTypes.FRIENDS, author__in=friends_ids),
                status=Post.Statuses.CHECKED,
            )
        return posts

    def merge_posts_to_feed(self, posts: dict) -> list[Post]:
        all_posts = []
        for post_queryset in posts.values():
            all_posts.extend(post_queryset)
        return all_posts

    def apply_sorting_strategy(self, posts: list[Post], strategy: "FeedSortingStrategy") -> list[Post]:
        return strategy.sort(self.user, posts)


class CommandHistoryService:
    UNDO_STACK_PREFIX = "post:undo:{post_type}:{post_id}"
    REDO_STACK_PREFIX = "post:redo:{post_type}:{post_id}"
    HISTORY_PREFIX = "post:history:{post_type}:{post_id}"
    MAX_STACK_SIZE = 10
    MAX_HISTORY_SIZE = 10
    STACK_TTL = 86_400

    @classmethod
    def _get_undo_key(cls, post_type: str, post_id: int) -> str:
        return cls.UNDO_STACK_PREFIX.format(post_type=post_type, post_id=post_id)

    @classmethod
    def _get_redo_key(cls, post_type: str, post_id: int) -> str:
        return cls.REDO_STACK_PREFIX.format(post_type=post_type, post_id=post_id)

    @classmethod
    def _get_history_key(cls, post_type: str, post_id: int) -> str:
        return cls.HISTORY_PREFIX.format(post_type=post_type, post_id=post_id)

    @staticmethod
    def _serialize_command(command: PostCommand) -> dict:
        if isinstance(command, UpdatePostCommand):
            return {
                "command_type": command.get_action_type(),
                "post_type": get_post_type(command.get_post()),
                "post_id": command.get_post().id,
                "old_data": command.old_data,
                "new_data": command.new_data,
            }
        if isinstance(command, DeletePostCommand):
            return {
                "command_type": command.get_action_type(),
                "post_type": get_post_type(command.get_post()),
                "post_id": command.get_post().id,
            }
        raise TypeError("Unknown command")

    @staticmethod
    def _deserialize_command(data: dict) -> PostCommand:
        post = get_post(data["post_type"], data["post_id"])

        if data["command_type"] == "UPDATE":
            return UpdatePostCommand(post, data["new_data"], data["old_data"])
        if data["command_type"] == "DELETE":
            return DeletePostCommand(post)
        raise TypeError(f"Unknown command type: {data.get('command_type')}")

    def add_to_undo_stack(self, post_type: str, post_id: int, command: PostCommand):
        serialized_command = self._serialize_command(command)
        cached_commands = cache.get(self._get_undo_key(post_type, post_id), [])
        if len(cached_commands) >= self.MAX_STACK_SIZE:
            cached_commands.pop(0)
        cached_commands.append(serialized_command)
        cache.set(self._get_undo_key(post_type, post_id), cached_commands, timeout=self.STACK_TTL)
        logger.info(f"Current undo stack: {cached_commands}")

    def pop_from_undo_stack(self, post_type: str, post_id: int) -> PostCommand | None:
        cached_commands = cache.get(self._get_undo_key(post_type, post_id), [])
        if len(cached_commands) == 0:
            return None
        command = cached_commands.pop()
        cache.set(self._get_undo_key(post_type, post_id), cached_commands, timeout=self.STACK_TTL)
        logger.info(f"Current undo stack: {cached_commands}")
        return self._deserialize_command(command)

    def add_to_redo_stack(self, post_type: str, post_id: int, command: PostCommand):
        serialized_command = self._serialize_command(command)
        cached_commands = cache.get(self._get_redo_key(post_type, post_id), [])
        cached_commands.append(serialized_command)
        cache.set(self._get_redo_key(post_type, post_id), cached_commands, timeout=self.STACK_TTL)
        logger.info(f"Current redo stack: {cached_commands}")

    def pop_from_redo_stack(self, post_type: str, post_id: int) -> PostCommand | None:
        cached_commands = cache.get(self._get_redo_key(post_type, post_id), [])
        if len(cached_commands) == 0:
            return None
        command = cached_commands.pop()
        cache.set(self._get_redo_key(post_type, post_id), cached_commands, timeout=self.STACK_TTL)
        logger.info(f"Current redo stack: {cached_commands}")
        return self._deserialize_command(command)

    def clear_redo_stack(self, post_type: str, post_id: int):
        cache.delete(self._get_redo_key(post_type, post_id))

    def add_to_history(self, post_type: str, post_id: int, user_id: int, action_type: str):
        history = self.get_post_history(post_type, post_id)
        if len(history) >= self.MAX_HISTORY_SIZE:
            history.pop()
        action = {
            "action_type": action_type,
            "user_id": user_id,
            "performed_at": timezone.now().isoformat(),
        }
        history.insert(0, action)
        cache.set(self._get_history_key(post_type, post_id), history, timeout=self.STACK_TTL)

    def get_post_history(self, post_type: str, post_id: int) -> list[dict]:
        return cache.get(self._get_history_key(post_type, post_id), [])

    def undo_command(self, post_type: str, post_id: int) -> tuple[bool, str]:
        last_command = self.pop_from_undo_stack(post_type, post_id)
        if last_command is None:
            return False, "No action."
        last_command.undo()
        self.add_to_redo_stack(post_type, post_id, last_command)
        return True, "The action was undone."

    def redo_command(self, post_type: str, post_id: int) -> tuple[bool, str]:
        last_command = self.pop_from_redo_stack(post_type, post_id)
        if last_command is None:
            return False, "No action."
        last_command.execute()
        self.add_to_undo_stack(post_type, post_id, last_command)
        return True, "The action was redone."


class PostCreationService:
    def create_post(self, author: User, post_type: str, data: dict) -> Post:
        command = CreatePostCommand(author, post_type, data)
        invoker = CommandInvoker(CommandHistoryService())
        invoker.execute_command(command, author)
        return command.get_post()


class PostUpdateService:
    def update_post(self, author: User, post_type: str, post: Post, new_data: dict) -> Post:
        post_factory_registry = PostFactoryRegistry()
        factory = post_factory_registry.get_factory(post_type)
        fields = factory.get_data_keys()
        post_dict = model_to_dict(post, fields)
        command = UpdatePostCommand(post, fields, new_data, post_dict)
        invoker = CommandInvoker(CommandHistoryService())
        invoker.execute_command(command, author)
        return command.get_post()


bus = PostsEventBus()
create_post_service = CreatePostService(bus)
users_service = UsersService()
bus.subscribe("post_created", users_service.show_notification)
