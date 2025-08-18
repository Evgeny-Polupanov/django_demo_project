# view.py
from examples.architecture.repository import UserRepository


def register_view(request):
    data = request.POST
    # base validate
    user = RegistrationHandler.handle(data['email'], data['password'])
    return JsonResponse({'status': 'success', 'user_id': user.id})

# handlers.py
class RegistrationHandler:

    def handle(self, data):
        if not is_valid_email(data['email']):
            raise ValidationError("Invalid email")
        user = UserService.create_user(data['email'], data['password'])
        NotificationService.send_welcome_email(user)
        return user


# services.py
class UserService:
    def __init__(self, repo: UserRepository):
        self.repo = repo

    def register(self, email, password):
        if self.repo.get_by_email(email):
            raise ValueError("User exists")
        user = self.repo.create(email=email)
        user.set_password(password)
        return user