import factory
from django.contrib.auth import get_user_model

User = get_user_model()

class UserFactory(factory.django.DjangoModelFactory):
    email = factory.Faker('email')
    bio = factory.Faker('text')
    date_of_birth = factory.Faker('date')
    username = factory.Faker('user_name')
    first_name = factory.Faker('first_name')
    last_name = factory.Faker('last_name')
    class Meta:
        model = User