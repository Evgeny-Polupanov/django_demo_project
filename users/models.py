from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _


class CustomUser(AbstractUser):
    RATINGS = [(i, str(i)) for i in range(11)]

    email = models.EmailField(_("email address"), unique=True)
    bio = models.TextField(_("bio"), blank=True, max_length=500)
    date_of_birth = models.DateField(_("date of birth"), blank=True, null=True)
    antispam_rating = models.IntegerField(_("antispam rating"), default=5, choices=RATINGS)
    is_banned = models.BooleanField(default=False)

    def __str__(self) -> str:
        return self.username

    def lower_rating(self):
        self.antispam_rating -= 1
