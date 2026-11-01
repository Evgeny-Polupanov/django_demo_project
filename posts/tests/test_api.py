import pytest


@pytest.mark.django_db
class TestPostView:
    """
    - Получение своих постов любого типа
    - Получение публичных постов (видно свои, друзей, остальных)
    - Получение постов для друзей (видно свои, друзей, не видно остальных)
    - Получение приватных постов (видно свои, не видно друзей, не видно остальных)
    - Корректность работы фильтрации (фильтр по тегам, фильтр по автору)
    - Получение постов несуществующего автора вернёт 404
    - Получение постов с фильтром по несуществующему тегу вернёт 200
    """
    URL = '/api/posts/'

    def test_can_view_own_posts(self, auth_client, user, post_public, post_private, post_only_friends):
        """Видим все свои посты любого типа"""
        posts = [post_public, post_private, post_only_friends]
        for post in posts:
            post.author = user
            post.save()

        response = auth_client.get(self.URL, data={'author': user.id})
        assert response.status_code == 200
        assert response.data['count'] == len(posts)
        for post in response.data['results']:
            assert post['author_id'] == user.id

    @pytest.mark.skip
    def test_can_view_other_public_posts(self, auth_client, other_user_one, post_public, post_private, post_only_friends,
                                         user):
        """Видим чужие публичные посты"""
        posts = [post_public, post_private, post_only_friends]
        for post in posts:
            post.author = other_user_one
            post.save()

        response = auth_client.get(self.URL, data={'author': other_user_one.id})
        assert response.status_code == 200
        assert response.data['count'] == 1 # видим только публичный пост
        for post in response.data['results']:
            assert post['author_id'] == user.id

