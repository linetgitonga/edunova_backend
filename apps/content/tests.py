from django.test import TestCase
from rest_framework.test import APIClient
from apps.users.models import User
from .models import Competency, LearningResource

class ContentTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username='teacher', password='pass', role='teacher')
        self.token = self.client.post('/api/v1/auth/login/', {'username': 'teacher', 'password': 'pass'}).data['access_token']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.token}')
        self.competency = Competency.objects.create(code='MATH.5.NUM.1', name='Number Operations', grade_level='Grade 5', subject='Mathematics', description='Test')

    def test_get_resources(self):
        response = self.client.get('/api/v1/content/resources/')
        self.assertEqual(response.status_code, 200)

    def test_create_resource(self):
        data = {'title': 'Test Resource', 'resource_type': 'video', 'difficulty_level': 'beginner', 'competencies': [self.competency.id]}
        response = self.client.post('/api/v1/content/resources/', data)
        self.assertEqual(response.status_code, 201)