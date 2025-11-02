from django.contrib.auth import views as auth_views
from django.urls import path
from rest_framework.permissions import AllowAny
from rest_framework.routers import SimpleRouter

from users.apps import UsersConfig
from users.views import (CustomTokenObtainPairView, CustomTokenRefreshView, UserCreateApiView, UserDestroyApiView,
                         UserRetrieveApiView, UsersListApiView, UserUpdateApiView)

app_name = UsersConfig.name

router = SimpleRouter()
urlpatterns = [
    path("", UsersListApiView.as_view(), name="user_list"),
    path("<int:pk>/", UserRetrieveApiView.as_view(), name="user_retrieve"),
    path("register/", UserCreateApiView.as_view(), name="register"),
    path("<int:pk>/delete/", UserDestroyApiView.as_view(), name="user_delete"),
    path("<int:pk>/update/", UserUpdateApiView.as_view(), name="user_update"),
    path(
        "login/",
        CustomTokenObtainPairView.as_view(permission_classes=(AllowAny,)),
        name="login",
    ),
    path(
        "token/refresh/",
        CustomTokenRefreshView.as_view(permission_classes=(AllowAny,)),
        name="token_refresh",
    ),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
]
urlpatterns += router.urls
