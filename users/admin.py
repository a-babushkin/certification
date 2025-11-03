from django.contrib import admin

from users.models import User


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    """Регистрация модели User в админ-панели"""

    list_display = ("last_name", "first_name", "id", "email")
