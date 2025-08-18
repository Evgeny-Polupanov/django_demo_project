from rest_framework import generics, status
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Friendship
from .serializers import FriendRequestSerializer, FriendshipSerializer
from .tasks import delete_old_friend_request


class SendFriendRequestView(generics.CreateAPIView):
    """View to send a friend request."""

    serializer_class = FriendRequestSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        to_user = serializer.validated_data["to_user"]
        if to_user == self.request.user:
            raise ValidationError("Cannot send request to yourself.")
        if Friendship.objects.filter(from_user=self.request.user, to_user=to_user).exists():
            raise ValidationError("Request already sent.")
        return Friendship.objects.create(from_user=self.request.user, to_user=to_user, status="pending")

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        friend_request = self.perform_create(serializer)

        deadline = 60 * 60 * 24 * 30
        delete_old_friend_request(args=[friend_request.id], countdown=deadline)

        return Response({"detail": "Friend request sent."}, status=status.HTTP_201_CREATED)


class AcceptFriendRequestView(generics.UpdateAPIView):
    """View to accept a friend request."""

    queryset = Friendship.objects.all()
    serializer_class = FriendshipSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        obj = super().get_object()
        if obj.to_user != self.request.user or obj.status != "pending":
            raise ValidationError("Invalid request.")
        return obj

    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.status = "accepted"
        instance.save()
        return Response({"detail": "Friend request accepted."}, status=status.HTTP_200_OK)


class RejectFriendRequestView(generics.UpdateAPIView):
    """View to reject a friend request."""

    queryset = Friendship.objects.all()
    serializer_class = FriendshipSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        obj = super().get_object()
        if obj.to_user != self.request.user or obj.status != "pending":
            raise ValidationError("Invalid request.")
        return obj

    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.status = "rejected"
        instance.save()
        return Response({"detail": "Friend request rejected."}, status=status.HTTP_200_OK)


class PendingFriendRequestListView(generics.ListAPIView):
    """View to list all pending friend requests."""

    serializer_class = FriendshipSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user.id
        return Friendship.objects.filter(status="pending", to_user=user)
