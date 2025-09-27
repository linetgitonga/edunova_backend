from django.test import TestCase
from rest_framework.test import APIClient
from apps.users.models import User

class ChatbotTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username='student', password='pass', role='student')
        self.token = self.client.post('/api/v1/auth/login/', {'username': 'student', 'password': 'pass'}).data['access_token']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.token}')

    def test_ask(self):
        data = {'question': 'Test question'}
        response = self.client.post('/api/v1/chatbot/ask/', data)
        self.assertEqual(response.status_code, 200)
        self.assertIn('response', response.data)