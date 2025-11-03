from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from users.permissions import IsActive

from .filters import NetworkNodeFilter, ProductFilter
from .models import NetworkNode, Product
from .serializers import (NetworkNodeCreateSerializer, NetworkNodeSerializer, NetworkNodeUpdateSerializer,
                          ProductSerializer)


class ProductViewSet(viewsets.ModelViewSet):
    """ViewSet для управления продуктами электроники."""

    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_class = ProductFilter
    permission_classes = [IsAuthenticated, IsActive]
    swagger_tags = ["Products"]


class NetworkNodeViewSet(viewsets.ModelViewSet):
    """ViewSet для управления иерархической сетью поставщиков."""

    queryset = NetworkNode.objects.all().select_related("supplier").prefetch_related("products")
    permission_classes = [IsAuthenticated, IsActive]
    filter_backends = [DjangoFilterBackend]
    filterset_class = NetworkNodeFilter
    swagger_tags = ["NetworkNodes"]

    def get_serializer_class(self):
        """Выбор сериализатора в зависимости от действия."""
        if self.action == "create":
            return NetworkNodeCreateSerializer
        elif self.action in ["update", "partial_update"]:
            return NetworkNodeUpdateSerializer
        return NetworkNodeSerializer

    def perform_update(self, serializer):
        """Запрещает обновление поля debt через API."""
        # Запрещаем обновление поля debt через API
        if "debt" in serializer.validated_data:
            serializer.validated_data.pop("debt")
        serializer.save()

    @action(detail=True, methods=["post"])
    def clear_debt(self, request, pk=None):
        """Сбрасывает задолженность перед поставщиком до нуля."""
        node = self.get_object()
        node.debt = 0
        node.save()
        return Response({"status": "debt cleared"})
