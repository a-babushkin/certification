from rest_framework import status
from rest_framework.test import APIClient, APITestCase
from rest_framework_simplejwt.tokens import AccessToken

from retail.models import Product, NetworkNode
from users.models import User
from users.services import get_full_name


class BaseViewSetTests(APITestCase):

    def setUp(self):
        """Начальные установки для тестирования"""
        self.user_active = User.objects.create(
            email="manager@mail.ru", is_staff=True, is_active=True, first_name="jan michael jar"
        )
        self.user_inactive = User.objects.create(
            email="user@mail.ru", is_staff=True, is_active=False, first_name="Vangelis"
        )

        self.product1 = Product.objects.create(title="Продукт 1", model="Модель 1", release_date="2025-09-01")
        self.product2 = Product.objects.create(title="Продукт 2", model="Модель 2", release_date="2025-09-02")
        self.product3 = Product.objects.create(title="Продукт 3", model="Модель 3", release_date="2025-09-03")
        self.product4 = Product.objects.create(title="Продукт 4", model="Модель 4", release_date="2025-09-04")
        self.product5 = Product.objects.create(title="Продукт 5", model="Модель 5", release_date="2025-09-05")

        self.network_node_1 = NetworkNode.objects.create(
            title="Завод Ильича",
            node_type="factory",
            email="factory@mail.ru",
            country="СССР",
            city="Ленинград",
            street="ул. Мира",
            house_number="10",
        )
        self.network_node_1.products.set([self.product1])

        self.network_node_2 = NetworkNode.objects.create(
            title="Пятерочка",
            node_type="retail",
            email="retail@mail.ru",
            country="Россия",
            city="Москва",
            street="ул. Дмитровка",
            house_number="22",
            supplier=self.network_node_1
        )
        self.network_node_2.products.set([self.product2, self.product3])

        self.network_node_3 = NetworkNode.objects.create(
            title="Ашот Аванесян",
            node_type="entrepreneur",
            email="entrepreneur@mail.ru",
            country="Армения",
            city="Ереван",
            street="ул. Микаяна",
            house_number="13",
            debt=102.50,
            supplier=self.network_node_2
        )
        self.network_node_3.products.set([self.product3, self.product4])

        self.access_token = str(AccessToken.for_user(self.user_active))
        self.client = APIClient()
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.access_token}")


class ProductViewSetTests(BaseViewSetTests):

    def test_list_products(self):
        """Тестирование получения списка продуктов"""
        response = self.client.get("/api/v1/products/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(Product.objects.count(), 5)

    def test_create_product(self):
        """Тестирование создания продукта"""
        data = {"title": "Телевизор", "model": "Sony", "release_date": "2025-03-09"}
        response = self.client.post("/api/v1/products/", data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Product.objects.count(), 6)
        self.assertEqual(Product.objects.get(id=response.data["id"]).title, "Телевизор")

    def test_ditail_product(self):
        """Тестирование вывода информации по конкретному продукту"""
        response = self.client.get(f"/api/v1/products/{self.product4.id}/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["title"], "Продукт 4")
        self.assertEqual(str(self.product4), "Продукт 4 (Модель 4)")

    def test_update_product(self):
        """Тестирование обновления продукта"""
        data = {
            "title": "SmartTV",
            "model": self.product4.model,
            "release_date": self.product4.release_date
        }
        response = self.client.put(f"/api/v1/products/{self.product4.id}/", data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.product4.refresh_from_db()
        self.assertEqual(self.product4.title, "SmartTV")
        self.assertEqual(self.product4.model, "Модель 4")

    def test_delete_product(self):
        """Тестирование удаления продукта"""
        response = self.client.delete(f"/api/v1/products/{self.product4.id}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Product.objects.count(), 4)

    def test_unauthenticated_user_access(self):
        """Тестирование доступа неаутентифицированного пользователя"""
        self.client.logout()
        response = self.client.get("/api/v1/products/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_not_is_active_user_access(self):
        """Тестирование доступа неактивного пользователя"""
        self.client.logout()
        self.access_token = str(AccessToken.for_user(self.user_inactive))
        self.client = APIClient()
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.access_token}")
        response = self.client.get("/api/v1/products/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_country_product_filter(self):
        """Тестирование фильтра Продукты доступные в определенной стране"""
        expected_ids = set(self.network_node_3.products.values_list('id', flat=True))

        response = self.client.get("/api/v1/products/?country=Армения")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        actual_ids = {item['id'] for item in response.data["results"]}

        self.assertEqual(response.data['count'], 2)
        self.assertEqual(actual_ids, expected_ids)


class NetworkNodeViewSetTests(BaseViewSetTests):

    def test_list_network_nodes(self):
        """Тестирование получения списка звеньев сети"""
        response = self.client.get("/api/v1/network-nodes/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(NetworkNode.objects.count(), 3)

    def test_create_network_node(self):
        """Тестирование создания звена сети"""
        data = {
            "title": "Новое Звено",
            "node_type": "factory",
            "email": "new-factory@mail.ru",
            "country": "Россия",
            "city": "Москва",
            "street": "ул. Фрунзе",
            "house_number": "7",
            "products": [self.product3.id, self.product4.id]
        }
        response = self.client.post("/api/v1/network-nodes/", data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(NetworkNode.objects.count(), 4)
        self.assertEqual(NetworkNode.objects.get(id=response.data["id"]).title, "Новое Звено")

    def test_ditail_comment(self):
        """Тестирование вывода информации по конкретному звену цепи"""
        response = self.client.get(f"/api/v1/network-nodes/{self.network_node_3.id}/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["title"], "Ашот Аванесян")
        self.assertEqual(str(self.network_node_3), "Индивидуальный предприниматель: Ашот Аванесян")

    def test_update_network_node(self):
        """Тестирование обновления звена сети"""
        data = {
            "title": "Измененное Звено",
            "node_type": self.network_node_3.node_type,
            "email": self.network_node_3.email,
            "country": self.network_node_3.country,
            "city": self.network_node_3.city,
            "street": self.network_node_3.street,
            "house_number": self.network_node_3.house_number,
            "products": [self.product3.id, self.product4.id]
        }
        response = self.client.put(f"/api/v1/network-nodes/{self.network_node_3.id}/", data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.network_node_3.refresh_from_db()
        self.assertEqual(self.network_node_3.title, "Измененное Звено")

    def test_perform_update_does_not_allow_debt_update(self):
        """Тестирование попытки изменить поле debt"""
        data = {'debt': 200, 'city': "Оренбург"}
        response = self.client.patch(f"/api/v1/network-nodes/{self.network_node_3.id}/", data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.network_node_3.refresh_from_db()
        self.assertEqual(self.network_node_3.debt, 102.50)
        self.assertEqual(self.network_node_3.city, 'Оренбург')

    def test_delete_network_node(self):
        """Тестирование удаления звена сети"""
        response = self.client.delete(f"/api/v1/network-nodes/{self.network_node_3.id}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(NetworkNode.objects.count(), 2)

    def test_unauthenticated_user_access(self):
        """Тестирование доступа неаутентифицированного пользователя"""
        self.client.logout()
        response = self.client.get("/api/v1/network-nodes/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_not_is_active_user_access(self):
        """Тестирование доступа неактивного пользователя"""
        self.client.logout()
        self.access_token = str(AccessToken.for_user(self.user_inactive))
        self.client = APIClient()
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.access_token}")
        response = self.client.get("/api/v1/network-nodes/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_country_network_node_filter(self):
        """Тестирование фильтра звеньев сети по стране"""
        response = self.client.get("/api/v1/network-nodes/?country=Армения")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(NetworkNode.objects.count(), 3)
        self.assertEqual(response.data['results'][0]['title'], "Ашот Аванесян")

    def test_clear_debt_not_resets_debt_to_zero(self):
        """Тестирование действия clear_debt"""
        response = self.client.post(f"/api/v1/network-nodes/{self.network_node_3.id}/clear_debt/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, {"status": "debt cleared"})
        self.network_node_3.refresh_from_db()
        self.assertEqual(self.network_node_3.debt, 0)

    def test_hierarchy_level_no_supplier(self):
        """Тестирование звена сети без поставщика"""
        self.assertEqual(self.network_node_1.hierarchy_level, 0)

    def test_hierarchy_level_one_supplier(self):
        """Тестирование звена сети с одним уровнем вложенности"""
        self.assertEqual(self.network_node_2.hierarchy_level, 1)

    def test_hierarchy_level_two_suppliers(self):
        """Тестирование звена сети с двумя уровнями вложенности"""
        self.assertEqual(self.network_node_3.hierarchy_level, 2)

    def test_hierarchy_level_exceeds_ten(self):
        """Тестирование глубины вложенности"""
        previous_node = self.network_node_1
        for i in range(1, 12):
            next_node = NetworkNode.objects.create(
                title=f'Дочернее звено {i}',
                node_type='retail',
                supplier=previous_node,
                email=f'child{i}@example.com',
                country='Country',
                city='City',
                street='Street',
                house_number=str(i + 1)
            )
            previous_node = next_node
        self.assertEqual(previous_node.hierarchy_level, 10)


class TestGetFullName(APITestCase):
    """Тестирование функции формирования полного имени пользователя"""

    class EmpStub:
        def __init__(self, first_name=None, last_name=None, email=None):
            self.first_name = first_name
            self.last_name = last_name
            self.email = email

    def test_full_name_present(self):
        """Вариант когда все поля заполнены"""
        emp = self.EmpStub(first_name="John", last_name="Doe", email="test@example.ru")
        self.assertEqual(get_full_name(emp), "John Doe")

    def test_first_name_only(self):
        """Вариант когда нет фамилии"""
        emp = self.EmpStub(first_name="John", last_name=None, email="test@example.ru")
        self.assertEqual(get_full_name(emp), "John")

    def test_last_name_only(self):
        """Вариант когда нет имени"""
        emp = self.EmpStub(first_name=None, last_name="Doe", email="test@example.ru")
        self.assertEqual(get_full_name(emp), "Doe")

    def test_no_names(self):
        """Вариант когда нет фамилии и имени"""
        emp = self.EmpStub(first_name=None, last_name=None, email="test@example.ru")
        self.assertEqual(get_full_name(emp), "test@example.ru")
