import pytest

from posts.models import Post
from posts.tests.factories import TagFactory, PostFactory


@pytest.fixture
def tag_factory():
    def create_tag(size=2, **kwargs):
        return  TagFactory.create_batch(size=size, **kwargs)
    return create_tag


@pytest.fixture
def tag():
    return TagFactory.create()


@pytest.fixture
def post_factory(tag):
    def create_post(size=2, **kwargs):
        posts = PostFactory.create_batch(size=size, **kwargs)
        return posts

    return create_post

@pytest.fixture
def post_public():
    return PostFactory.create()


@pytest.fixture
def post_only_friends():
    return PostFactory.create(visibility=Post.VisibilityTypes.FRIENDS)


@pytest.fixture
def post_private():
    return PostFactory.create(visibility=Post.VisibilityTypes.PRIVATE)


@pytest.fixture
def post_empty_tag():
    post = PostFactory.create()
    return post

