from django.db import models
from apps.users.models import User

class Conversation(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    timestamp = models.DateTimeField(auto_now_add=True)
    question = models.TextField()
    response = models.TextField()
    helpful = models.BooleanField(default=False)