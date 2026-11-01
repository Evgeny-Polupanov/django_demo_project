from abc import ABC, abstractmethod

from django.contrib.auth import get_user_model

from posts.models import Post, Reaction, ReactionConnection


User = get_user_model()


class ReactionState(ABC):
    def __init__(self, user: User, post: Post, post_type: str):
        self._user = user
        self._post = post
        self._post_type = post_type

    @abstractmethod
    def toggle_reaction(self, reaction_id: int):
        pass


class NoReactionState(ReactionState):
    def toggle_reaction(self, reaction_id: int):
        connection = ReactionConnection.objects.create(
            reaction_id=reaction_id,
            user_id=self._user.pk,
            post_id=self._post.pk,
            post_type=self._post_type,
        )
        connection.save()
        return connection


class SingleReactionState(ReactionState):
    def toggle_reaction(self, reaction_id: int):
        connection = ReactionConnection.objects.filter(
            user_id=self._user.pk, post_id=self._post.pk, post_type=self._post_type,
        ).first()
        if connection and connection.reaction_id == reaction_id:
            connection.delete()
            return None
        connection.delete()
        new_connection = ReactionConnection.objects.create(
            reaction_id=reaction_id,
            user_id=self._user.pk,
            post_id=self._post.pk,
            post_type=self._post_type,
        )
        new_connection.save()
        return new_connection


class ReactionContext:
    def __init__(self, user: User, post_type: str, post: Post, reaction: Reaction):
        self.user = user
        self.post_type = post_type
        self.post = post
        self.reaction = reaction
        self._state = self._get_state()

    def _get_state(self):
        reaction_connection = ReactionConnection.objects.filter(
            user_id=self.user.pk,
            post_id=self.post.pk,
            post_type=self.post_type,
        ).exists()
        if reaction_connection:
            return SingleReactionState(self.user, self.post, self.post_type)
        return NoReactionState(self.user, self.post, self.post_type)

    def toggle_reaction(self, reaction_id: int):
        result = self._state.toggle_reaction(reaction_id)
        self._state = self._get_state()
        return result
