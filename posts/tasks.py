import io
import logging

from celery import shared_task
from django.conf import settings

from posts.utils import get_s3_client


logger = logging.getLogger(__name__)

def get_image_path(image_key):
    parts = image_key.split("/image")
    return parts[0]

@shared_task
def generate_images(image_key):
    raise Exception("Not implemented")
    s3 = get_s3_client()
    bucket = settings.AWS_STORAGE_BUCKET_NAME
    original = io.BytesIO()
    s3.download_fileobj(bucket, image_key, original)
    original.seek(0)

    for size in ['large', 'medium', 'small']:
        original.seek(0)
        s3.upload_fileobj(
            original,
            settings.AWS_STORAGE_BUCKET_NAME,
            f"{get_image_path(image_key)}/{size}.{image_key.rsplit('.', 1)[-1]}",
        )

    logger.info("Saving image copies for image %s", image_key)
