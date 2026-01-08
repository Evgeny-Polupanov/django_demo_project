from django.contrib.auth import get_user_model
from django.http import HttpRequest

from antispam.handlers import AntispamHandler
from antispam.tasks import antispam_full_check
from examples.patterns.proxy.world_examples.django_queryset_lazy import QuerySet
from posts.commands import CommandInvoker, DeletePostCommand, RestorePostCommand, UpdatePostCommand
from posts.feed_strategies import MostPopularStrategy, OnlyFriendsStrategy
from posts.models import Post
from posts.services import CommandHistoryService, NewsFeedService, create_post_service
from posts.signals import post_created

User = get_user_model()


class CreatePostHandler:
    def handle(self, user, content):
        is_valid = AntispamHandler().handle_fast_checks(user.id, content)
        if not is_valid:
            antispam_full_check.delay(user.id)
            return False, "Spam detected."
        try:
            Post(author=user, content=content).save()
            post_created.send(sender=CreatePostHandler, user_id=user.id)
            create_post_service.send_notification(user.id, content)
        except Exception():
            return False, "Server error"
        return True, None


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
        post = Post.objects.get(pk=post_id)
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
        post = Post.objects.get(pk=post_id)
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
        post = Post.objects.get(pk=post_id)
        if post is None:
            return False, "Post was deleted permanently."
        if post.deleted_at is None:
            return False, "Post is not deleted."
        if post.author != user:
            return False, "Only the author can restore the post."
        command = RestorePostCommand(post)
        invoker = CommandInvoker(CommandHistoryService())
        invoker.execute_command(command, user)
        return True, "Post was restored."


class UndoPostActionHandler:
    def handle(self, user: User, post_id: int) -> tuple[bool, str]:
        post = Post.objects.get(pk=post_id)
        if post.author != user:
            return False, "Only the author can undo the post actions."
        history_service = CommandHistoryService()
        last_command = history_service.pop_from_undo_stack(post_id)
        if last_command is None:
            return False, "No action."
        last_command.undo()
        history_service.add_to_redo_stack(post_id, last_command)
        history_service.add_to_history(post_id, user.id, last_command.get_action_type())
        return True, "The action was undone."


class RedoPostActionHandler:
    def handle(self, user: User, post_id: int) -> tuple[bool, str]:
        post = Post.objects.get(pk=post_id)
        if post.author != user:
            return False, "Only the author can redo the post actions."
        history_service = CommandHistoryService()
        last_command = history_service.pop_from_redo_stack(post_id)
        if last_command is None:
            return False, "No action."
        last_command.execute()
        history_service.add_to_undo_stack(post_id, last_command)
        history_service.add_to_history(post_id, user.id, last_command.get_action_type())
        return True, "The action was redone."
