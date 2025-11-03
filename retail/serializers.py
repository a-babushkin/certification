from rest_framework import serializers

from .models import NetworkNode, Product


class ProductSerializer(serializers.ModelSerializer):
    """Сериализатор для модели Product. Включает все поля модели."""

    class Meta:
        model = Product
        fields = "__all__"


class NetworkNodeSerializer(serializers.ModelSerializer):
    """Сериализатор для детального отображения узлов сети."""

    hierarchy_level = serializers.ReadOnlyField()
    supplier_title = serializers.CharField(source="supplier.title", read_only=True)
    products_info = ProductSerializer(source="products", many=True, read_only=True)

    class Meta:
        model = NetworkNode
        fields = [
            "id",
            "title",
            "node_type",
            "email",
            "country",
            "city",
            "street",
            "house_number",
            "products",
            "supplier",
            "supplier_title",
            "debt",
            "created_at",
            "hierarchy_level",
            "products_info",
        ]
        read_only_fields = ["debt", "created_at", "hierarchy_level"]


class NetworkNodeCreateSerializer(serializers.ModelSerializer):
    """Сериализатор для создания новых узлов сети."""

    class Meta:
        model = NetworkNode
        fields = "__all__"
        read_only_fields = ["debt", "created_at"]


class NetworkNodeUpdateSerializer(serializers.ModelSerializer):
    """Сериализатор для обновления узлов сети. Задолженность нельзя изменить."""

    class Meta:
        model = NetworkNode
        fields = "__all__"
        read_only_fields = ["debt", "created_at"]
