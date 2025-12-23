from antispam.handlers import AntispamHandler
from antispam.tasks import antispam_full_check
from posts.models import Post
from posts.services import create_post_service
from posts.signals import post_created


class CreatePostHandler:
    def handle(self, user, content):
        is_valid = AntispamHandler().handle_fast_checks(user.id, content)
        if not is_valid:
            antispam_full_check.delay(user.id)
            return False, "Spam detected."
        try:
            Post(author=user, content=content).save()
            post_created.send(sender=CreatePostHandler, user_id=user.id)
            create_post_service.send_notification(user.id, content)
        except Exception():
            return False, "Server error"
        return True, None


class GetPostsHandler:
    pass
