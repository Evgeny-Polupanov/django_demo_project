import pytest

from posts.models import Post, Tag
from users.models import CustomUser


@pytest.fixture
def create_posts():
    """Создание тестовых постов."""
    user = CustomUser.objects.create(
        email="test@test.com",
    )

    tag_first = Tag.objects.create(tag="first")
    tag_second = Tag.objects.create(tag="second")

    post_first = Post.objects.create(
        visibility="private",
        author=user,
        content="first",
    )
    post_first.tags.add(tag_first)

    post_second = Post.objects.create(
        visibility="private",
        author=user,
        content="second",
    )
    post_second.tags.add(tag_second)

    return {
        "user": user,
        "posts": {
            "first": post_first,
            "second": post_second,
        },
        "tags": {
            "first": tag_first,
            "second": tag_second,
        },
    }


@pytest.mark.django_db
def test_post_list(create_posts):
    """Тест списка постов."""
    overall_count = 2
    assert Post.objects.count() == overall_count

    assert create_posts["posts"]["first"].content == "first"
    assert create_posts["posts"]["second"].content == "second"

    assert create_posts["posts"]["first"].author.email == "test@test.com"
    assert create_posts["posts"]["second"].author.email == "test@test.com"

    assert create_posts["posts"]["first"].tags.count() == 1
    assert create_posts["posts"]["first"].tags.contains(create_posts["tags"]["first"])
    assert create_posts["posts"]["second"].tags.count() == 1
    assert create_posts["posts"]["second"].tags.contains(create_posts["tags"]["second"])
