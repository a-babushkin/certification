from rest_framework.generics import CreateAPIView, DestroyAPIView, ListAPIView, RetrieveAPIView, UpdateAPIView
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from users.models import User
from users.permissions import IsActive
from users.serializer import UserSerializer


class UserCreateApiView(CreateAPIView):
    """Представление для создания (регистрации) нового пользователя"""

    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = (AllowAny,)
    swagger_tags = ["Users"]

    def perform_create(self, serializer):
        """метод кеширующий пароль при создании пользователя"""
        user = serializer.save(is_active=True)
        user.set_password(user.password)
        user.save()


class UsersListApiView(ListAPIView):
    """Представление получения списка пользователей"""

    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = (IsAdminUser,)
    ordering_fields = ["email"]
    swagger_tags = ["Users"]


class UserRetrieveApiView(RetrieveAPIView):
    """Представление получения детализации пользователя"""

    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = (IsAdminUser | IsActive,)
    swagger_tags = ["Users"]


class UserUpdateApiView(UpdateAPIView):
    """Представление обновления пользователя"""

    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = (IsAdminUser | IsActive,)
    swagger_tags = ["Users"]

    def perform_update(self, serializer):
        """метод кеширующий пароль при обновлении пользователя"""
        user = serializer.save(is_active=True)
        user.set_password(user.password)
        user.save()


class UserDestroyApiView(DestroyAPIView):
    """Представление удаления пользователя"""

    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = (IsAdminUser | IsActive,)
    swagger_tags = ["Users"]


class CustomTokenObtainPairView(TokenObtainPairView):
    """Кастомное представление для получения пары JWT-токенов (access и refresh)."""

    swagger_tags = ["Users"]


class CustomTokenRefreshView(TokenRefreshView):
    """Кастомное представление для обновления JWT access токена."""

    swagger_tags = ["Users"]
