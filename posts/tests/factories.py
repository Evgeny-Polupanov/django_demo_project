import factory

from posts.models import Post, Tag
from users.tests.factories import UserFactory


class TagFactory(factory.django.DjangoModelFactory):
    tag = factory.Faker("word")

    class Meta:
        model = Tag


class PostFactory(factory.django.DjangoModelFactory):
    author = factory.SubFactory(UserFactory)
    content = factory.Faker('text')

    @factory.post_generation
    def tags(self, create, extracted, **yan):
        """
        Автоматически добавляет указанные теги к созданному посту.
        """
        if create:
            tags = [TagFactory() for _ in range(3)]
            self.tags.set(tags)
    class Meta:
        model = Post