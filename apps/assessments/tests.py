from django.test import TestCase
from rest_framework.test import APIClient
from apps.users.models import User
from apps.content.models import Competency
from .models import Quiz, Question

class AssessmentsTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username='student', password='pass', role='student')
        self.token = self.client.post('/api/v1/auth/login/', {'username': 'student', 'password': 'pass'}).data['access_token']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.token}')
        self.competency = Competency.objects.create(code='MATH.5.NUM.1', name='Number Operations', grade_level='Grade 5', subject='Mathematics', description='Test')
        self.quiz = Quiz.objects.create(title='Test Quiz', competency=self.competency)
        self.question = Question.objects.create(quiz=self.quiz, text='Test Question', question_type='multiple_choice', options=[{'id': 'a', 'text': 'A'}], correct_answer='a')

    def test_get_quizzes(self):
        response = self.client.get('/api/v1/assessments/quizzes/')
        self.assertEqual(response.status_code, 200)

    def test_start_quiz(self):
        response = self.client.post(f'/api/v1/assessments/quizzes/{self.quiz.id}/start/')
        self.assertEqual(response.status_code, 200)
        self.assertIn('attempt_id', response.data)