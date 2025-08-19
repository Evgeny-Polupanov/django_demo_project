from rest_framework import generics, permissions

from notifications.tasks import delete_all_notifications


class DeleteAllUserNotifications(generics.DestroyAPIView):
    """Delete all notifications for a user."""
    permission_classes = (permissions.IsAuthenticated,)

    def delete(self, request, *args, **kwargs):
        user_id = request.user.id
        delete_all_notifications(user_id)
