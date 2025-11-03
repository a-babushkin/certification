from rest_framework import status
from rest_framework.test import APIClient, APITestCase
from rest_framework_simplejwt.tokens import AccessToken

from users.models import User


class BaseUsersApiTests(APITestCase):
    """Базовый класс для начальных настроек приложения Users"""

    def setUp(self):
        """Начальные установки для тестирования"""
        self.user = User.objects.create(
            email="user@mail.ru", is_staff=True, first_name="Arthur", last_name="Conan Doyle"
        )

        self.admin_user = User.objects.create(
            email="admin@example.com",
            last_name="Moor",
            first_name="Demy",
            password="password123",
            is_staff=True,
            is_superuser=True,
        )
        self.normal_user = User.objects.create(
            email="user@example.com",
            last_name="Kravets",
            first_name="Leny",
            password="password123",
        )
        self.access_token = str(AccessToken.for_user(self.user))
        self.client = APIClient()
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.access_token}")

        self.client.force_authenticate(user=self.admin_user)


class UserApiTests(BaseUsersApiTests):

    def test_user_create(self):
        """Тест на создание пользователя"""
        data = {"email": "newuser@example.com", "password": "password123"}
        response = self.client.post("/users/register/", data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(email="newuser@example.com").exists())

    def test_user_list(self):
        """Тест на получение списка пользователей"""
        response = self.client.get("/users/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreater(len(response.data), 0)

    def test_user_retrieve(self):
        """Тест на получение данных пользователя"""
        response = self.client.get("/users/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["results"][0]["email"], "admin@example.com")
        self.assertEqual(str(self.admin_user), "admin@example.com Demy Moor")

    def test_user_update(self):
        """Тест на обновление пользователя"""
        data = {"email": "updateduser@example.com", "password": "newpassword123"}
        response = self.client.put(f"/users/{self.normal_user.id}/update/", data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.normal_user.refresh_from_db()
        self.assertEqual(self.normal_user.email, "updateduser@example.com")

    def test_user_delete(self):
        """Тест на удаление пользователя"""
        response = self.client.delete(f"/users/{self.normal_user.id}/delete/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(User.objects.filter(id=self.normal_user.id).exists())
