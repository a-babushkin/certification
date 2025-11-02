from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models


class Product(models.Model):
    """Описание модели Продукта"""

    title = models.CharField(max_length=255, verbose_name="Название")
    model = models.CharField(max_length=255, verbose_name="Модель")
    release_date = models.DateField(verbose_name="Дата выхода на рынок")

    class Meta:
        verbose_name = "Продукт"
        verbose_name_plural = "Продукты"
        ordering = ["title"]

    def __str__(self):
        return f"{self.title} ({self.model})"


class NetworkNode(models.Model):
    """Описание модели Звена Сети"""

    NODE_TYPES = (
        ("factory", "Завод"),
        ("retail", "Розничная сеть"),
        ("entrepreneur", "Индивидуальный предприниматель"),
    )

    title = models.CharField(max_length=255, verbose_name="Название")
    node_type = models.CharField(max_length=20, choices=NODE_TYPES, verbose_name="Тип звена")

    # Контакты:
    email = models.EmailField(verbose_name="E-mail")
    country = models.CharField(max_length=100, verbose_name="Страна")
    city = models.CharField(max_length=100, verbose_name="Город")
    street = models.CharField(max_length=255, verbose_name="Улица")
    house_number = models.CharField(max_length=20, verbose_name="Номер дома")

    # Продукты:
    products = models.ManyToManyField(Product, related_name="network_nodes", verbose_name="Продукты")

    # Поставщик (предыдущий по иерархии объект сети)
    supplier = models.ForeignKey(
        "self", on_delete=models.SET_NULL, null=True, blank=True, related_name="clients", verbose_name="Поставщик"
    )

    # Задолженность перед поставщиком в денежном выражении с точностью до копеек.
    debt = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(Decimal("0.00"))],
        verbose_name="Задолженность перед поставщиком",
    )

    # Время создания (заполняется автоматически при создании)
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Время создания")

    class Meta:
        verbose_name = "Звено сети"
        verbose_name_plural = "Звенья сети"
        ordering = ["title"]

    def __str__(self):
        return f"{self.get_node_type_display()}: {self.title}"

    @property
    def hierarchy_level(self):
        """Создает вычисляемое поле уровня иерархии"""
        if self.supplier is None:
            return 0  # Завод (начальный уровень)

        level = 0
        current = self.supplier
        while current is not None:
            level += 1
            current = current.supplier
            if level >= 10:
                break
        return level
