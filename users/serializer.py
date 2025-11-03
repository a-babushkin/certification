from rest_framework.serializers import ModelSerializer

from users.models import User


class UserSerializer(ModelSerializer):
    """Сериализатор для User все поля"""

    class Meta:
        model = User
        fields = "__all__"
