import io
import logging
import mimetypes

from celery import shared_task
from django.conf import settings
from PIL import Image

from posts.models import ImagePost, Post
from posts.utils import get_s3_client


logger = logging.getLogger(__name__)


def get_image_path(image_key):
    parts = image_key.split("/image")
    return parts[0]


IMAGE_SIZES = {
    "large": (1024, 1024),
    "medium": (512, 512),
    "small": (256, 256),
}


@shared_task
def generate_images(image_key: str, absolute_path: str, post_id: str):
    s3 = get_s3_client()
    with open(absolute_path) as f:
        image = f.read()
        s3.upload_fileobj(
            image,
            settings.AWS_STORAGE_BUCKET_NAME,
            image_key,
            ExtraArgs={
                "ContentType": image.content_type,
            },
        )
    bucket = settings.AWS_STORAGE_BUCKET_NAME

    original = io.BytesIO()
    s3.download_fileobj(bucket, image_key, original)
    original.seek(0)

    image = Image.open(original)
    image.load()
    image_format = image.format

    folder, filename = image_key.rsplit("/", 1)
    extension = filename.rsplit(".", 1)[-1]
    content_type = mimetypes.types_map.get(f".{extension.lower()}", "application/octet-stream")

    for size_name, max_dimensions in IMAGE_SIZES.items():
        resized = image.copy()
        resized.thumbnail(max_dimensions)

        buffer = io.BytesIO()
        resized.save(buffer, format=image_format)
        buffer.seek(0)

        s3.upload_fileobj(
            buffer,
            bucket,
            f"{folder}/{size_name}.{extension}",
            ExtraArgs={"ContentType": content_type},
        )
        logger.info("Uploaded %s copy (%dx%d) for %s", size_name, *resized.size, image_key)

    post = ImagePost.objects.get(id=post_id)
    post.status = Post.Statuses.CHECKED
    post.save()
