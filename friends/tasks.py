from friends.models import Friendship
from project.celery import app


@app.task
def delete_old_friend_request(request_id):
    """Delete an outdated friend request."""
    request = Friendship.objects.get(id=request_id)
    if request.status == "pending":
        request.delete()
