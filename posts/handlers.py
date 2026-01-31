import logging

from django.contrib.auth import get_user_model
from django.db.models import QuerySet
from django.http import HttpRequest

from posts.commands import CommandInvoker, CreatePostCommand, DeletePostCommand, UpdatePostCommand
from posts.factories import PostFactoryRegistry
from posts.feed_strategies import MostPopularStrategy, OnlyFriendsStrategy
from posts.models import Post
from posts.services import CommandHistoryService, NewsFeedService, PostCreationService, create_post_service
from posts.signals import post_created

User = get_user_model()
logger = logging.getLogger(__name__)


class CreatePostHandler:
    def handle(self, user: User, post_type: str, data: dict) -> tuple[bool, str | None, Post | None]:
        try:
            registry = PostFactoryRegistry()
            if post_type not in registry.get_available_types():
                raise ValueError("Unknown post type")
            post = PostCreationService().create_post(user, post_type, data)
            # command = CreatePostCommand(user, content)
            # invoker = CommandInvoker(CommandHistoryService())
            # invoker.execute_command(command, user)

            post_created.send(sender=CreatePostHandler, user_id=user.id)
            create_post_service.send_notification(user.id, post_type)
            return True, None, post
        except Exception as e:
            logger.exception(e)
            return False, "Server error", None


class GetPostsHandler:
    def __init__(self, request: HttpRequest, queryset: QuerySet):
        self.user = request.user
        self.request = request
        self.queryset = queryset

    def get_sorting_strategy(self):
        feed_type = self.request.GET.get("feed_type", NewsFeedService.FeedTypes.MOST_POPULAR.value)
        match feed_type:
            case NewsFeedService.FeedTypes.ONLY_FRIENDS.value:
                return OnlyFriendsStrategy()
            case NewsFeedService.FeedTypes.MOST_POPULAR.value:
                return MostPopularStrategy()
            case _:
                return None

    def handle(self):
        strategy = self.get_sorting_strategy()
        if strategy is None:
            return None

        news_feed_service = NewsFeedService(self.request, self.queryset)
        base_queryset = news_feed_service.get_visible_posts()
        return news_feed_service.get_posts(base_queryset, strategy)


class UpdatePostHandler:
    def handle(self, user: User, post_id: int, new_content: str) -> tuple[bool, str]:
        post = Post.objects.get_all_posts().filter(pk=post_id).first()
        if post is None or post.deleted_at is not None:
            return False, "Post was deleted."
        if post.author != user:
            return False, "Only the author can update the post."
        if new_content == post.content:
            return False, "Post content hasn't changed."
        command = UpdatePostCommand(post, new_content, post.content)
        invoker = CommandInvoker(CommandHistoryService())
        invoker.execute_command(command, user)
        return True, "Post was updated."


class DeletePostHandler:
    def handle(self, user: User, post_id: int) -> tuple[bool, str]:
        post = Post.objects.get_all_posts().filter(pk=post_id).first()
        if post is None or post.deleted_at is not None:
            return False, "Post was deleted."
        if post.author != user:
            return False, "Only the author can delete the post."
        command = DeletePostCommand(post)
        invoker = CommandInvoker(CommandHistoryService())
        invoker.execute_command(command, user)
        return True, "Post was deleted."


class RestorePostHandler:
    def handle(self, user: User, post_id: int) -> tuple[bool, str]:
        post = Post.all_objects.get_all_posts().filter(pk=post_id).first()
        if post is None:
            return False, "Post was deleted permanently."
        if post.deleted_at is None:
            return False, "Post is not deleted."
        if post.author != user:
            return False, "Only the author can restore the post."
        if post.deleted_at:
            return UndoPostActionHandler().handle(user, post_id)
        return True, "Post was restored."


class UndoPostActionHandler:
    def handle(self, user: User, post_id: int) -> tuple[bool, str]:
        post = Post.all_objects.get_all_posts().filter(pk=post_id).first()
        if post is None:
            return False, "Post was deleted permanently."
        if post.author != user:
            return False, "Only the author can undo the post actions."
        history_service = CommandHistoryService()
        return history_service.undo_command(post_id)


class RedoPostActionHandler:
    def handle(self, user: User, post_id: int) -> tuple[bool, str]:
        post = Post.all_objects.get_all_posts().filter(pk=post_id).first()
        if post is None:
            return False, "Post was deleted permanently."
        if post.author != user:
            return False, "Only the author can redo the post actions."
        history_service = CommandHistoryService()
        return history_service.redo_command(post_id)
