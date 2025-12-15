from collections import defaultdict
from collections.abc import Callable

from django.contrib.auth import get_user_model
from django.db import models

from friends.models import Friendship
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

        reaction_context = ReactionContext(self.user, post)
        result = reaction_context.toggle_reaction(reaction.pk)

        reaction_connection = ReactionConnection.objects.filter(post=post, reaction=reaction, user=self.user)
        if reaction_connection.exists():
            reaction_connection.first().delete()
            return None
        reaction = ReactionConnection.objects.create(post_id=post.pk, reaction_id=reaction.pk, user_id=self.user.pk)

        reaction.save()
        return reaction


bus = PostsEventBus()
create_post_service = CreatePostService(bus)
users_service = UsersService()
bus.subscribe("post_created", users_service.show_notification)
