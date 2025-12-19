from abc import ABC, abstractmethod

from django.contrib.auth import get_user_model

from posts.models import Post, ReactionConnection, Reaction

User = get_user_model()


class ReactionState(ABC):
    def __init__(self, user: User, post: Post):
        self._user = user
        self._post = post

    @abstractmethod
    def toggle_reaction(self, reaction_id: int):
        pass


class NoReactionState(ReactionState):
    def toggle_reaction(self, reaction_id: int):
        prev_connections = (ReactionConnection.objects.filter(user_id=self._user.pk, post_id=self._post.pk))
        for prev_connection in prev_connections:
            prev_connection.delete()
        connection = ReactionConnection.objects.create(
            reaction_id=reaction_id,
            user_id=self._user.pk,
            post_id=self._post.pk,
        )
        connection.save()
        return connection


class SingleReactionState(ReactionState):
    def toggle_reaction(self, reaction_id: int):
        connection = (ReactionConnection.objects.filter(reaction_id=reaction_id, user_id=self._user.pk,
                                                        post_id=self._post.pk).first())
        if connection:
            connection.delete()
        return connection


class ReactionContext:
    def __init__(self, user: User, post: Post, reaction: Reaction):
        self.user = user
        self.post = post
        self.reaction = reaction
        self._state = self._get_state()

    def _get_state(self):
        reaction_connection = ReactionConnection.objects.filter(
            user_id=self.user.pk,
            post_id=self.post.pk,
            reaction_id=self.reaction.pk,
        ).exists()
        if reaction_connection:
            return SingleReactionState(self.user, self.post)
        return NoReactionState(self.user, self.post)

    def toggle_reaction(self, reaction_id: int):
        result = self._state.toggle_reaction(reaction_id)
        self._state = self._get_state()
        return result
