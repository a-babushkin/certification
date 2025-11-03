from django.urls import include, path
from rest_framework.routers import DefaultRouter

from retail.apps import RetailConfig

from .views import NetworkNodeViewSet, ProductViewSet

app_name = RetailConfig.name

router = DefaultRouter()
router.register(r"product", ProductViewSet)
router.register(r"network_node", NetworkNodeViewSet)
urlpatterns = [
    path("", include(router.urls)),
]
