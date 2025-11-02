from django.core.management import BaseCommand

from retail.models import NetworkNode, Product
from users.models import User


class Command(BaseCommand):
    """Команда для настройки начальных значений"""

    product1 = Product.objects.create(title="Продукт 1", model="Модель 1", release_date="2025-09-01")
    product2 = Product.objects.create(title="Продукт 2", model="Модель 2", release_date="2025-09-02")
    product3 = Product.objects.create(title="Продукт 3", model="Модель 3", release_date="2025-09-03")
    product4 = Product.objects.create(title="Продукт 4", model="Модель 4", release_date="2025-09-04")
    product5 = Product.objects.create(title="Продукт 5", model="Модель 5", release_date="2025-09-05")

    network_node_1 = NetworkNode.objects.create(
        title="Завод Ильича",
        node_type="factory",
        email="factory@mail.ru",
        country="СССР",
        city="Ленинград",
        street="ул. Мира",
        house_number="10",
    )
    network_node_1.products.set([product1])

    network_node_2 = NetworkNode.objects.create(
        title="Пятерочка",
        node_type="retail",
        email="retail@mail.ru",
        country="Россия",
        city="Москва",
        street="ул. Дмитровка",
        house_number="22",
        supplier=network_node_1,
    )
    network_node_2.products.set([product2, product3])

    network_node_3 = NetworkNode.objects.create(
        title="Ашот Аванесян",
        node_type="entrepreneur",
        email="entrepreneur@mail.ru",
        country="Армения",
        city="Ереван",
        street="ул. Микаяна",
        house_number="13",
        debt=102.50,
        supplier=network_node_2,
    )
    network_node_3.products.set([product3, product4])

    def handle(*args, **options):

        # Создаем суперпользователя, если он еще не существует
        user, created = User.objects.get_or_create(
            email="admin@mail.ru",
            defaults={
                "last_name": "Admin",
                "first_name": "Admin",
                "is_active": True,
                "is_staff": True,
                "is_superuser": True,
            },
        )
        if created:
            user.set_password("password")
            user.save()

        user, created = User.objects.get_or_create(
            email="user@mail.ru",
            defaults={
                "last_name": "User",
                "first_name": "User",
                "is_active": True,
                "is_staff": True,
            },
        )
        if created:
            user.set_password("password")
            user.save()
