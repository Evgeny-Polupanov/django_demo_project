
import pytest
from django.contrib.auth import get_user_model
from django.test import Client

from users.tests.factories import UserFactory
User = get_user_model()
TEST_USER_LOGIN = 'test_user'
TEST_USER_PASSWORD = 'testpassword@123'
TEST_USER_EMAIL = 'testpassword@mail.ru'

@pytest.fixture
def user_factory():
    def create_user(size=2, **kwargs):
        return UserFactory.create_batch(size=size, **kwargs)
    return create_user


@pytest.fixture
def other_user_one():
    """Для тестирования взаимодействия/видимости объектов между разными пользователями"""
    return UserFactory.create()


@pytest.fixture
def other_user_two():
    """Для тестирования взаимодействия/видимости объектов между разными пользователями"""
    return UserFactory.create()


@pytest.fixture
def user():
    """Основной пользователь, который используется в аутентификации"""
    return User.objects.create_user(username=TEST_USER_LOGIN, password=TEST_USER_PASSWORD, email=TEST_USER_EMAIL)


@pytest.fixture
def auth_client(user):
    client = Client()
    client.login(username=TEST_USER_LOGIN, password=TEST_USER_PASSWORD)
    return client


@pytest.fixture
def no_auth_client():
    client = Client()
    return client
