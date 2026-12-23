from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient, APITestCase


class ProductoApiTests(APITestCase):
    def setUp(self):
        self.username = 'gestor'
        self.password = 'Prueba-segura-123'
        get_user_model().objects.create_user(
            username=self.username,
            password=self.password,
        )
        self.client.login(username=self.username, password=self.password)

    def test_producto_crud_y_validaciones(self):
        list_url = reverse('producto-list')
        create_response = self.client.post(
            list_url,
            {'nombre': 'Teclado', 'precio': '25.90', 'stock': 10},
            format='json',
        )

        self.assertEqual(create_response.status_code, status.HTTP_201_CREATED)
        product_id = create_response.data['id']

        list_response = self.client.get(list_url)
        self.assertEqual(list_response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(list_response.data), 1)

        detail_url = reverse('producto-detail', args=[product_id])
        detail_response = self.client.get(detail_url)
        self.assertEqual(detail_response.status_code, status.HTTP_200_OK)
        self.assertEqual(detail_response.data['nombre'], 'Teclado')

        duplicate_response = self.client.post(
            list_url,
            {'nombre': 'Teclado', 'precio': '30.00', 'stock': 2},
            format='json',
        )
        self.assertEqual(duplicate_response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('nombre', duplicate_response.data)

        update_response = self.client.put(
            detail_url,
            {'nombre': 'Teclado mecánico', 'precio': '49.99', 'stock': 5},
            format='json',
        )
        self.assertEqual(update_response.status_code, status.HTTP_200_OK)
        self.assertEqual(update_response.data['nombre'], 'Teclado mecánico')

        delete_response = self.client.delete(detail_url)
        self.assertEqual(delete_response.status_code, status.HTTP_200_OK)
        self.assertIn('mensaje', delete_response.data)

        missing_response = self.client.put(
            detail_url,
            {'nombre': 'Inexistente', 'precio': '1.00', 'stock': 0},
            format='json',
        )
        self.assertEqual(missing_response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertIn('error', missing_response.data)

    def test_api_y_pantalla_requieren_inicio_de_sesion(self):
        self.client.logout()

        login_page = self.client.get(reverse('login'))
        self.assertEqual(login_page.status_code, status.HTTP_200_OK)
        self.assertContains(login_page, 'Iniciar sesión')

        api_response = self.client.get(reverse('producto-list'))
        self.assertEqual(api_response.status_code, status.HTTP_403_FORBIDDEN)

        page_response = self.client.get(reverse('productos-ui'))
        self.assertEqual(page_response.status_code, status.HTTP_302_FOUND)
        self.assertEqual(
            page_response.url,
            f"{reverse('login')}?next={reverse('productos-ui')}",
        )

        login_response = self.client.post(
            reverse('login'),
            {'username': self.username, 'password': self.password},
        )
        self.assertEqual(login_response.status_code, status.HTTP_302_FOUND)
        self.assertEqual(login_response.url, reverse('productos-ui'))

        authenticated_root = self.client.get(reverse('login'))
        self.assertEqual(authenticated_root.status_code, status.HTTP_302_FOUND)
        self.assertEqual(authenticated_root.url, reverse('productos-ui'))

        page_response = self.client.get(reverse('productos-ui'))
        self.assertEqual(page_response.status_code, status.HTTP_200_OK)
        self.assertContains(page_response, 'Administración de productos')
        self.assertContains(page_response, 'JSON devuelto por la API')
        self.assertContains(page_response, reverse('producto-list'))

    def test_api_session_requires_csrf_for_changes(self):
        client = APIClient(enforce_csrf_checks=True)
        self.assertTrue(client.login(username=self.username, password=self.password))

        list_url = reverse('producto-list')
        product = {'nombre': 'Mouse', 'precio': '10.00', 'stock': 2}
        rejected_response = client.post(list_url, product, format='json')
        self.assertEqual(rejected_response.status_code, status.HTTP_403_FORBIDDEN)

        page_response = client.get(reverse('productos-ui'))
        self.assertEqual(page_response.status_code, status.HTTP_200_OK)
        csrf_token = client.cookies['csrftoken'].value

        accepted_response = client.post(
            list_url,
            product,
            format='json',
            HTTP_X_CSRFTOKEN=csrf_token,
        )
        self.assertEqual(accepted_response.status_code, status.HTTP_201_CREATED)
