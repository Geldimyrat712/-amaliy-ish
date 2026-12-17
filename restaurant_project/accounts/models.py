from django.contrib.auth.models import AbstractUser
from django.db import models

from .validators import phone_validator


class User(AbstractUser):
    """Mijoz / xodim. Standart Django foydalanuvchisiga telefon va manzil qo'shilgan."""

    phone = models.CharField("Telefon", max_length=20, blank=True, validators=[phone_validator])
    address = models.CharField("Manzil", max_length=255, blank=True)

    class Meta:
        verbose_name = "Foydalanuvchi"
        verbose_name_plural = "Foydalanuvchilar"

    def display_name(self):
        return self.get_full_name() or self.username
