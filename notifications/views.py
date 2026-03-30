import logging

from rest_framework import generics, permissions
from rest_framework.response import Response

from notifications.tasks import delete_all_notifications
from users.permissions import IsNotBanned

logger = logging.getLogger(__name__)


class DeleteAllUserNotifications(generics.DestroyAPIView):
    """Delete all notifications for a user."""
    permission_classes = (permissions.IsAuthenticated, IsNotBanned)

    def delete(self, request, *args, **kwargs):
        user_id = request.user.id
        logger.info("Deleting all notifications for user %s", user_id)
        delete_all_notifications(user_id)
        return Response(status=204)
