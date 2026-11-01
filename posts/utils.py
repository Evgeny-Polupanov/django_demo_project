import boto3
from botocore.config import Config
from django.conf import settings

from posts.models import get_post_model
from posts.serializers import ImagePostSerializer, PollPostSerializer, TextPostSerializer, VideoPostSerializer


def get_post_serializer(post_type: str):
    serializer_map = {
        "text": TextPostSerializer,
        "image": ImagePostSerializer,
        "video": VideoPostSerializer,
        "poll": PollPostSerializer,
    }
    return serializer_map.get(post_type)


def get_post(post_type: str, post_id: int):
    post_model = get_post_model(post_type)
    return post_model.objects.filter(pk=post_id).first()


def get_post_reactions_key(post_id: int, post_type: str):
    return (post_id, post_type)


def get_s3_client():
    return boto3.client(
        "s3",
        endpoint_url=settings.AWS_S3_ENDPOINT_URL,
        aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
        aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
        config=Config(signature_version="s3v4", s3={"addressing_style": "path"}),
    )
