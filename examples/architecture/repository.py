from django.contrib.auth import get_user_model


User = get_user_model()

class UserRepository:
    def get_by_email(self, email):
        return User.objects.filter(email=email).first()

    def create(self, email, password):
        user = User.objects.create(email=email)
        user.set_password(password)
        return user
