from django.contrib.auth import get_user_model

from celery_application import CeleryQueues, app

User = get_user_model()

@app.task(queue=CeleryQueues.antispam)
def antispam_full_check(user_id):
    """A task for fully checking spam in all the user's posts."""
    user = User.objects.get(id=user_id)
