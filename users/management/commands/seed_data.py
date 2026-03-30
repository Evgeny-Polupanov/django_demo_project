import random

from django.core.management.base import BaseCommand
from factory import Faker, Iterator, LazyAttribute, Sequence
from factory.django import DjangoModelFactory, ImageField

from friends.models import Friendship
from posts.models import ImagePost, PollPost, Post, Reaction, ReactionConnection, TextPost, VideoPost
from users.models import CustomUser

SEED_PASSWORD = "testpass123"

VIDEO_URLS = [
    "https://youtube.com/watch?v=dQw4w9WgXcQ",
    "https://youtube.com/watch?v=9bZkp7q19f0",
    "https://youtube.com/watch?v=JGwWNGJdvx8",
    "https://vimeo.com/148751763",
    "https://youtube.com/watch?v=kJQP7kiw5Fk",
    "https://youtube.com/watch?v=RgKAFK5djSk",
]


class UserFactory(DjangoModelFactory):
    class Meta:
        model = CustomUser

    username = Sequence(lambda n: f"user_{n}")
    email = LazyAttribute(lambda obj: f"{obj.username}@example.com")
    first_name = Faker("first_name")
    last_name = Faker("last_name")
    bio = Faker("text", max_nb_chars=200)
    date_of_birth = Faker("date_of_birth", minimum_age=18, maximum_age=80)

    @classmethod
    def _create(cls, model_class, *args, **kwargs):
        user = model_class(*args, **kwargs)
        user.set_password(SEED_PASSWORD)
        user.save()
        return user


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
    video_url = Iterator(VIDEO_URLS)
    duration = Faker("pyint", min_value=30, max_value=600)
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

        # Удаляем seed-данные, но сохраняем superuser/testuser
        Friendship.objects.all().delete()
        TextPost.objects.all().delete()
        ImagePost.objects.all().delete()
        VideoPost.objects.all().delete()
        PollPost.objects.all().delete()
        Reaction.objects.all().delete()
        ReactionConnection.objects.all().delete()
        CustomUser.objects.filter(is_superuser=False).delete()

        users = UserFactory.create_batch(20)
        self.stdout.write(self.style.SUCCESS(f"Created {len(users)} users (password: {SEED_PASSWORD})"))

        # Добавляем testuser в пул если есть
        testuser = CustomUser.objects.filter(username="testuser").first()
        all_users = list(users)
        if testuser:
            all_users.append(testuser)

        for user in all_users:
            potential_friends = random.sample(all_users, k=min(random.randint(3, 8), len(all_users) - 1))
            for friend in potential_friends:
                if (
                    user != friend
                    and not Friendship.objects.filter(from_user=user, to_user=friend).exists()
                    and not Friendship.objects.filter(from_user=friend, to_user=user).exists()
                ):
                    status = random.choice(["pending", "accepted", "accepted", "accepted"])
                    Friendship.objects.create(from_user=user, to_user=friend, status=status)
        self.stdout.write(self.style.SUCCESS("Created friendships"))

        for user in all_users:
            TextPostFactory.create_batch(random.randint(1, 3), author=user)
            ImagePostFactory.create_batch(random.randint(1, 2), author=user)
            VideoPostFactory.create_batch(random.randint(1, 2), author=user)
            if random.random() > 0.5:
                PollPostFactory.create_batch(random.randint(1, 2), author=user)

        emoji_list = ["👍", "❤️", "😂", "🔥", "👏"]
        reactions = [Reaction.objects.get_or_create(emoji=e)[0] for e in emoji_list]
        for post in TextPost.objects.all():
            for _ in range(random.randint(0, 5)):
                user = random.choice(all_users)
                reaction = random.choice(reactions)
                ReactionConnection.objects.get_or_create(
                    post_id=post.id,
                    post_type="text",
                    user=user,
                    defaults={"reaction": reaction},
                )

        self.stdout.write(self.style.SUCCESS("Created posts and reactions"))
        self.stdout.write(self.style.SUCCESS("Database seeding completed!"))
