from django.contrib.auth import get_user_model
from django.http import HttpRequest

from antispam.handlers import AntispamHandler
from antispam.tasks import antispam_full_check
from examples.patterns.proxy.world_examples.django_queryset_lazy import QuerySet
from posts.models import Post
from posts.services import NewsFeedService, create_post_service
from posts.signals import post_created

User = get_user_model()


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
    def __init__(self, user: User, request: HttpRequest, queryset: QuerySet):
        self.user = user
        self.request = request
        self.queryset = queryset

    def handle(self):
        return NewsFeedService(self.user, self.request, self.queryset).get_visible_posts()
