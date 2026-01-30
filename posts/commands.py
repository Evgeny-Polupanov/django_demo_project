from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

from django.contrib.auth import get_user_model
from django.utils import timezone

from posts.models import Post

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
    def __init__(self, user: User, content: str):
        self.user = user
        self.content = content
        self.post = None

    def execute(self) -> bool:
        self.post = Post(author=self.user, content=self.content)
        self.post.save()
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
    def __init__(self, post: Post, new_content: str, old_content: str):
        self.post = post
        self.new_content = new_content
        self.old_content = old_content

    def execute(self) -> bool:
        self.post.content = self.new_content
        self.post.save()
        return True

    def undo(self) -> bool:
        self.post.content = self.old_content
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
        content = command.get_post().content
        if success:
            if command.is_undoable():
                self._history_service.add_to_undo_stack(command.get_post().id, command)
            self._history_service.clear_redo_stack(command.get_post().id)
            self._history_service.add_to_history(
                command.get_post().id, user.id, command.get_action_type(), content
            )
            return True
        return False
