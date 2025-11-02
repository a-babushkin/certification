from django_filters import rest_framework as filters

from .models import NetworkNode, Product


class NetworkNodeFilter(filters.FilterSet):
    """Фильтрация звеньев сети по стране"""
    country = filters.CharFilter(
        field_name='country',
        lookup_expr='iexact',
        help_text='Фильтр по стране (точное совпадение)'
    )

    country_contains = filters.CharFilter(
        field_name='country',
        lookup_expr='icontains',
        help_text='Фильтр по части названия страны'
    )

    country_startswith = filters.CharFilter(
        field_name='country',
        lookup_expr='istartswith',
        help_text='Фильтр по началу названия страны'
    )

    city = filters.CharFilter(field_name="city", lookup_expr="iexact")
    node_type = filters.ChoiceFilter(choices=NetworkNode.NODE_TYPES)

    class Meta:
        model = NetworkNode
        fields = ["country", "city", "node_type"]


class ProductFilter(filters.FilterSet):
    """Фильтрация продуктов по стране через связанные звенья сети"""
    country = filters.CharFilter(
        field_name='network_nodes__country',
        lookup_expr='iexact',
        help_text='Фильтр по стране, где продается продукт'
    )

    class Meta:
        model = Product
        fields = ['title', 'model', 'release_date']