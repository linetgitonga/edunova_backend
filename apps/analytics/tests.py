from django.test import TestCase
from rest_framework.test import APIClient
from apps.users.models import User
from apps.content.models import Competency
from .models import CompetencyMastery

class AnalyticsTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username='student', password='pass', role='student')
        self.token = self.client.post('/api/v1/auth/login/', {'username': 'student', 'password': 'pass'}).data['access_token']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.token}')
        self.competency = Competency.objects.create(code='MATH.5.NUM.1', name='Number Operations', grade_level='Grade 5', subject='Mathematics', description='Test')
        CompetencyMastery.objects.create(user=self.user, competency=self.competency, mastery_level=0.85)

    def test_student_progress(self):
        response = self.client.get('/api/v1/analytics/student-progress/')
        self.assertEqual(response.status_code, 200)
        self.assertIn('overall_progress', response.data)