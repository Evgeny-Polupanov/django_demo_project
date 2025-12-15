from abc import ABC, abstractmethod

from django.contrib.auth import get_user_model

from posts.models import Post, ReactionConnection

User = get_user_model()


class ReactionState(ABC):
    def __init__(self, user: User, post: Post):
        self._user = user
        self._post = post

    @abstractmethod
    def toggle_reaction(self, reaction_id: int):
        pass


class SingleReactionState(ReactionState):
    def toggle_reaction(self, reaction_id: int):
        connection = (ReactionConnection.objects.filter(reaction_id=reaction_id, user_id=self._user.pk,
                                                        post_id=self._post.pk).first())
        connection.delete()
        return connection


class NoReactionState(ReactionState):
    def toggle_reaction(self, reaction_id: int):
        pass


class ReactionContext:
    def __init__(self, user: User, post: Post):
        self.user = user
        self.post = post
        self._state = self._get_state()

    def _get_state(self):
        reaction_connection = ReactionConnection.objects.filter(user_id=self.user.pk, post_id=self.post.pk).exists()
        if reaction_connection:
            return NoReactionState(self.user, self.post)
        return SingleReactionState(self.user, self.post)

    def toggle_reaction(self, reaction_id: int):
        result = self._state.toggle_reaction(reaction_id)
        self._state = self._get_state()
        return result
