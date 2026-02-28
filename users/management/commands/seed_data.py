import random

from django.core.management.base import BaseCommand
from factory import Faker, Iterator, Sequence
from factory.django import DjangoModelFactory, ImageField

from friends.models import Friendship
from posts.models import ImagePost, PollPost, Post, Reaction, ReactionConnection, TextPost, VideoPost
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


class TextPostFactory(DjangoModelFactory):
    class Meta:
        model = TextPost

    author = Iterator(CustomUser.objects.all())
    text_content = Faker("paragraph", nb_sentences=3)
    visibility = Post.VisibilityTypes.PUBLIC
    status = Post.Statuses.CHECKED


class ImagePostFactory(DjangoModelFactory):
    class Meta:
        model = ImagePost

    author = Iterator(CustomUser.objects.all())
    image = ImageField(color="blue", filename="example.jpg")
    caption = Faker("paragraph", nb_sentences=3)
    visibility = Post.VisibilityTypes.PUBLIC
    status = Post.Statuses.CHECKED


class VideoPostFactory(DjangoModelFactory):
    class Meta:
        model = VideoPost

    author = Iterator(CustomUser.objects.all())
    video_url = Faker("url")
    thumbnail = ImageField(color="blue", filename="example.jpg")
    duration = Faker("pyint")
    visibility = Post.VisibilityTypes.PUBLIC
    status = Post.Statuses.CHECKED


class PollPostFactory(DjangoModelFactory):
    class Meta:
        model = PollPost

    author = Iterator(CustomUser.objects.all())
    question = Faker("sentence")
    options = ["Option 1", "Option 2", "Option 3"]
    visibility = Post.VisibilityTypes.PUBLIC
    status = Post.Statuses.CHECKED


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
        Reaction.objects.all().delete()
        ReactionConnection.objects.all().delete()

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

        poll_post_random_float = 0.5
        for user in users:
            TextPostFactory.create_batch(random.randint(1, 3), author=user)
            ImagePostFactory.create_batch(random.randint(1, 3), author=user)
            VideoPostFactory.create_batch(random.randint(1, 3), author=user)
            if random.random() > poll_post_random_float:
                PollPostFactory.create_batch(random.randint(1, 3), author=user)

        emoji_list = ["👍", "❤️", "😂", "🔥", "👏"]
        reactions = [Reaction.objects.get_or_create(emoji=e)[0] for e in emoji_list]
        for post in TextPost.objects.all():
            for _ in range(random.randint(0, 5)):
                user = random.choice(users)
                reaction = random.choice(reactions)
                ReactionConnection.objects.get_or_create(
                    post_id=post.id,
                    post_type="text",
                    user=user,
                    defaults={"reaction": reaction},
                )

        self.stdout.write(self.style.SUCCESS("Created posts"))

        self.stdout.write(self.style.SUCCESS("Database seeding completed!"))
