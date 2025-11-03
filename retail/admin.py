from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html

from .models import NetworkNode, Product


class CityFilter(admin.SimpleListFilter):
    """Фильтр по городам для админ-панели. Показывает уникальные города."""

    title = "Город"
    parameter_name = "city"

    def lookups(self, request, model_admin):
        """Метод возвращает список уникальных городов из базы данных."""
        cities = NetworkNode.objects.order_by("city").values_list("city", flat=True).distinct()
        return [(city, city) for city in cities if city]

    def queryset(self, request, queryset):
        """Метод применяет фильтр по выбранному городу."""
        if self.value():
            return queryset.filter(city=self.value())
        return queryset


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """Регистрация модели продуктов в админ-панели"""

    list_display = ("title", "model", "release_date", "get_countries")
    list_filter = ("release_date",)
    search_fields = ("title", "model")

    def get_countries(self, obj):
        """Возвращает список стран для связанных узлов сети"""
        return ", ".join(set(node.country for node in obj.network_nodes.all()))

    get_countries.short_description = "Страны"


@admin.register(NetworkNode)
class NetworkNodeAdmin(admin.ModelAdmin):
    """Регистрация модели звеньев сети в админ-панели с расширенной настройкой"""

    list_display = (
        "title",
        "node_type",
        "hierarchy_level_display",
        "supplier_link",
        "city",
        "country",
        "debt",
        "created_at",
    )
    list_filter = ("node_type", CityFilter, "country", "created_at")
    search_fields = ("title", "email", "city", "country")
    readonly_fields = ("created_at", "hierarchy_level_display")
    actions = ["clear_debt"]

    def hierarchy_level_display(self, obj):
        """Кастомный метод для отображения уровня иерархии с цветовым кодированием"""
        level = obj.hierarchy_level
        colors = {0: "green", 1: "yellow", 2: "red"}
        color = colors.get(level, "gray")
        return format_html('<span style="color: {}; font-weight: bold;">Уровень {}</span>', color, level)

    hierarchy_level_display.short_description = "Уровень иерархии"

    def supplier_link(self, obj):
        """Кастомный метод для создания кликабельной ссылки на поставщика"""
        if obj.supplier:
            url = reverse("admin:retail_networknode_change", args=[obj.supplier.id])
            return format_html('<a href="{}">{}</a>', url, obj.supplier.title)
        return "-"

    supplier_link.short_description = "Поставщик"

    def clear_debt(self, request, queryset):
        """Обнуляет задолженность у выбранных объектов."""
        updated = queryset.update(debt=0)
        self.message_user(request, f"Задолженность очищена для {updated} объектов")

    clear_debt.short_description = "Очистить задолженность перед поставщиком"

    fieldsets = (
        ("Основная информация", {"fields": ("title", "node_type", "hierarchy_level_display")}),
        ("Контактная информация", {"fields": ("email", "country", "city", "street", "house_number")}),
        ("Продукты", {"fields": ("products",)}),
        ("Иерархия и финансы", {"fields": ("supplier", "debt")}),
        ("Системная информация", {"fields": ("created_at",), "classes": ("collapse",)}),
    )
