import logging

from django.db.models import Q
from rest_framework import generics, status
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from users.permissions import IsNotBanned

from .models import Friendship
from .serializers import (
    FriendRequestSerializer,
    FriendRequestWithDetailsSerializer,
    FriendshipSerializer,
    FriendWithDetailsSerializer,
)

logger = logging.getLogger(__name__)


class SendFriendRequestView(generics.CreateAPIView):
    """View to send a friend request."""

    serializer_class = FriendRequestSerializer
    permission_classes = [IsAuthenticated, IsNotBanned]

    def perform_create(self, serializer):
        to_user = serializer.validated_data["to_user"]
        if to_user == self.request.user:
            raise ValidationError("Cannot send request to yourself.")
        if Friendship.objects.filter(from_user=self.request.user, to_user=to_user).exists():
            raise ValidationError("Request already sent.")

        # Проверяем ограничение на количество друзей (5000)
        current_friends_count = Friendship.objects.filter(
            Q(from_user=self.request.user) | Q(to_user=self.request.user),
            status=Friendship.StatusChoices.ACCEPTED
        ).count()

        if current_friends_count >= 5000:
            raise ValidationError("Maximum number of friends reached (5000).")

        friendship = Friendship.objects.create(from_user=self.request.user, to_user=to_user, status="pending")
        logger.info("Friend request sent: user %s -> user %s", self.request.user.id, to_user.id)
        return friendship

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return Response({"detail": "Friend request sent."}, status=status.HTTP_201_CREATED)


class AcceptFriendRequestView(generics.UpdateAPIView):
    """View to accept a friend request."""

    queryset = Friendship.objects.all()
    serializer_class = FriendshipSerializer
    permission_classes = [IsAuthenticated, IsNotBanned]

    def get_object(self):
        obj = super().get_object()
        if obj.to_user != self.request.user or obj.status != "pending":
            raise ValidationError("Invalid request.")
        return obj

    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.status = "accepted"
        instance.save()
        logger.info("Friend request accepted: %s accepted request from %s", request.user.id, instance.from_user.id)
        return Response({"detail": "Friend request accepted."}, status=status.HTTP_200_OK)


class RejectFriendRequestView(generics.UpdateAPIView):
    """View to reject a friend request."""

    queryset = Friendship.objects.all()
    serializer_class = FriendshipSerializer
    permission_classes = [IsAuthenticated, IsNotBanned]

    def get_object(self):
        obj = super().get_object()
        if obj.to_user != self.request.user or obj.status != "pending":
            raise ValidationError("Invalid request.")
        return obj

    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.status = "rejected"
        instance.save()
        logger.info("Friend request rejected: %s rejected request from %s", request.user.id, instance.from_user.id)
        return Response({"detail": "Friend request rejected."}, status=status.HTTP_200_OK)


class PendingFriendRequestListView(generics.ListAPIView):
    """View to list all pending friend requests."""

    serializer_class = FriendRequestWithDetailsSerializer
    permission_classes = [IsAuthenticated, IsNotBanned]

    def get_queryset(self):
        return Friendship.objects.filter(
            status="pending", to_user=self.request.user
        ).select_related("from_user", "to_user")


class FriendsListView(generics.ListAPIView):
    """Просмотр списка всех друзей пользователя."""

    serializer_class = FriendWithDetailsSerializer
    permission_classes = [IsAuthenticated, IsNotBanned]

    def get_queryset(self):
        user = self.request.user
        return Friendship.objects.filter(
            Q(from_user=user) | Q(to_user=user),
            status=Friendship.StatusChoices.ACCEPTED
        ).select_related("from_user", "to_user")


class SentFriendRequestsListView(generics.ListAPIView):
    """Просмотр отправленных заявок в друзья."""

    serializer_class = FriendshipSerializer
    permission_classes = [IsAuthenticated, IsNotBanned]

    def get_queryset(self):
        user = self.request.user
        return Friendship.objects.filter(from_user=user, status=Friendship.StatusChoices.PENDING)


class RemoveFriendView(generics.DestroyAPIView):
    """Удаление друга."""

    queryset = Friendship.objects.all()
    permission_classes = [IsAuthenticated, IsNotBanned]

    def get_object(self):
        obj = super().get_object()
        if not (obj.from_user == self.request.user or obj.to_user == self.request.user):
            raise ValidationError("Invalid request.")
        if obj.status != Friendship.StatusChoices.ACCEPTED:
            raise ValidationError("Not a friend.")
        return obj

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        logger.info("Friend removed: user %s removed friendship %s", request.user.id, instance.id)
        self.perform_destroy(instance)
        return Response({"detail": "Friend removed."}, status=status.HTTP_204_NO_CONTENT)
