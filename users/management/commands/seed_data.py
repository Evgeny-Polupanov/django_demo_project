import random

from django.core.management.base import BaseCommand
from factory import Faker, Iterator, Sequence
from factory.django import DjangoModelFactory

from friends.models import Friendship
from posts.factories import TextPostFactory
from posts.models import Post, get_all_posts, TextPost, ImagePost, VideoPost, PollPost
from users.models import CustomUser


class UserFactory(DjangoModelFactory):
    class Meta:
        model = CustomUser

    username = Sequence(lambda n: f"user_{n}")
    email = Sequence(lambda n: f"user_{n}@example.com")
    first_name = Faker("first_name")
    last_name = Faker("last_name")
    bio = Faker("text", max_nb_chars=200)
    date_of_birth = Faker("date_of_birth", minimum_age=18, maximum_age=80)
    password = Faker("password")


class PostFactory(DjangoModelFactory):
    class Meta:
        model = Post

    author = Iterator(CustomUser.objects.all())
    content = Faker("paragraph", nb_sentences=3)


class Command(BaseCommand):
    help = "Seeds the database with 20 users, friendships, and posts"

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.SUCCESS("Starting database seeding..."))

        CustomUser.objects.all().delete()
        Friendship.objects.all().delete()
        TextPost.objects.all().delete()
        ImagePost.objects.all().delete()
        VideoPost.objects.all().delete()
        PollPost.objects.all().delete()

        users = UserFactory.create_batch(20)
        self.stdout.write(self.style.SUCCESS(f"Created {len(users)} users"))

        for _, user in enumerate(users):
            potential_friends = random.sample(list(users), k=random.randint(3, 8))
            for friend in potential_friends:
                if (
                    user != friend
                    and not Friendship.objects.filter(
                        from_user=user,
                        to_user=friend,
                    ).exists()
                ):
                    status = random.choice(["pending", "accepted", "rejected"])
                    Friendship.objects.create(
                        from_user=user,
                        to_user=friend,
                        status=status,
                    )
        self.stdout.write(self.style.SUCCESS("Created friendships"))

        for user in users:
            num_posts = random.randint(0, 10)
            TextPostFactory.create_batch(num_posts, author=user)
        self.stdout.write(self.style.SUCCESS("Created posts"))

        self.stdout.write(self.style.SUCCESS("Database seeding completed!"))
