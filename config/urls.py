from django.contrib import admin
from django.urls import include, path
from drf_yasg import openapi
from drf_yasg.views import get_schema_view
from rest_framework import permissions
from rest_framework.routers import DefaultRouter

from retail.views import NetworkNodeViewSet, ProductViewSet

schema_view = get_schema_view(
    openapi.Info(
        title="Retail API",
        default_version="v1",
        description="Документация по API для доступа к приложению онлайн платформа-торговой сети электроники",
        terms_of_service="https://127.0.0.1:8000/",
        contact=openapi.Contact(email="admin@mail.ru"),
        license=openapi.License(name="BSD License"),
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
)


router = DefaultRouter()
router.register(r"network-nodes", NetworkNodeViewSet)
router.register(r"products", ProductViewSet)


urlpatterns = [
    path("admin/", admin.site.urls),
    path('api/v1/', include(router.urls)),
    # path("retail/", include("retail.urls", namespace="retail")),
    path("users/", include("users.urls", namespace="users")),
    path("swagger<format>/", schema_view.without_ui(cache_timeout=0), name="schema-json"),
    path(
        "swagger/",
        schema_view.with_ui("swagger", cache_timeout=0),
        name="schema-swagger-ui",
    ),
    path("redoc/", schema_view.with_ui("redoc", cache_timeout=0), name="schema-redoc"),
]
