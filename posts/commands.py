from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

from django.contrib.auth import get_user_model
from django.utils import timezone

from posts.factories import PostFactoryRegistry
from posts.models import Post, get_post_type


if TYPE_CHECKING:
    from posts.services import CommandHistoryService

User = get_user_model()


class PostCommand(ABC):
    @abstractmethod
    def execute(self) -> bool:
        pass

    @abstractmethod
    def undo(self) -> bool:
        pass

    @abstractmethod
    def get_action_type(self) -> str:
        pass

    @abstractmethod
    def get_post(self) -> Post:
        pass

    def is_undoable(self) -> bool:
        return True


class CreatePostCommand(PostCommand):
    def __init__(self, user: User, post_type: str, data: dict):
        self.user = user
        self.data = data
        self.post = None
        post_factory_registry = PostFactoryRegistry()
        self.factory = post_factory_registry.get_factory(post_type)

    def execute(self) -> bool:
        self.post = self.factory.create_post(self.user, self.data)
        return True

    def undo(self) -> bool:
        return True

    def get_action_type(self) -> str:
        return "CREATE"

    def get_post(self) -> Post:
        if not self.post:
            raise ValueError("Post has not been created yet")
        return self.post

    def is_undoable(self) -> bool:
        return False


class UpdatePostCommand(PostCommand):
    def __init__(self, post: Post, field_keys: list[str], new_data: dict, old_data: dict):
        self.post = post
        self.new_data = new_data
        self.old_data = old_data
        self.fields = field_keys

    def execute(self) -> bool:
        for field in self.fields:
            setattr(self.post, field, self.new_data[field])
        self.post.save()
        return True

    def undo(self) -> bool:
        for field in self.fields:
            setattr(self.post, field, self.old_data[field])
        self.post.save()
        return True

    def get_action_type(self) -> str:
        return "UPDATE"

    def get_post(self) -> Post:
        return self.post


class DeletePostCommand(PostCommand):
    def __init__(self, post: Post):
        self.post = post

    def execute(self) -> bool:
        self.post.deleted_at = timezone.now()
        self.post.save()
        return True

    def undo(self) -> bool:
        self.post.deleted_at = None
        self.post.save()
        return True

    def get_action_type(self) -> str:
        return "DELETE"

    def get_post(self) -> Post:
        return self.post


class CommandInvoker:
    def __init__(self, history_service: "CommandHistoryService"):
        self._history_service = history_service

    def execute_command(self, command: PostCommand, user: User) -> bool:
        success = command.execute()
        if success:
            if command.is_undoable():
                self._history_service.add_to_undo_stack(
                    get_post_type(command.get_post()), command.get_post().id, command
                )
            self._history_service.clear_redo_stack(get_post_type(command.get_post()), command.get_post().id)
            self._history_service.add_to_history(
                get_post_type(command.get_post()), command.get_post().id, user.id, command.get_action_type()
            )
            return True
        return False
