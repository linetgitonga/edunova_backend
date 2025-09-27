from django.db import models
from apps.users.models import User
from apps.content.models import Competency

class Quiz(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    competency = models.ForeignKey(Competency, on_delete=models.CASCADE)
    is_adaptive = models.BooleanField(default=False)
    question_count = models.IntegerField(default=10)
    estimated_duration = models.IntegerField(default=20)
    difficulty_level = models.CharField(max_length=20, default='intermediate')
    created_at = models.DateTimeField(auto_now_add=True)

class Question(models.Model):
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='questions')
    text = models.TextField()
    question_type = models.CharField(max_length=20, choices=[('multiple_choice', 'Multiple Choice')])
    difficulty = models.FloatField(default=1.0)
    options = models.JSONField(default=list)
    correct_answer = models.CharField(max_length=255, blank=True)

class QuizAttempt(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE)
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    score = models.IntegerField(null=True, blank=True)
    max_score = models.IntegerField(default=10)
    responses = models.JSONField(default=list)  # Store answers