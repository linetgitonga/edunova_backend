from django.db import models
from apps.users.models import User
from apps.content.models import Competency

class CompetencyMastery(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    competency = models.ForeignKey(Competency, on_delete=models.CASCADE)
    mastery_level = models.FloatField(default=0.0)
    last_updated = models.DateTimeField(auto_now=True)