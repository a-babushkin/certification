from django.contrib.auth.models import AbstractUser
from django.db import models

from users.services import get_full_name


class User(AbstractUser):
    """Модель сотрудника.
    На всякий случай напоминаю, что модель пользователя AbstractUser уже содержит в себе основные поля. ☺"""

    username = None

    email = models.EmailField(verbose_name="E-mail", unique=True, help_text="Введите электронную почту")

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    def __str__(self):
        return f"{self.email} {get_full_name(self)}"

    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"
        ordering = ["email"]
