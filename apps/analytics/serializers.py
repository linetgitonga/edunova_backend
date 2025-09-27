from rest_framework import serializers
from .models import CompetencyMastery
from apps.content.serializers import CompetencySerializer

class CompetencyMasterySerializer(serializers.ModelSerializer):
    competency = CompetencySerializer(read_only=True)

    class Meta:
        model = CompetencyMastery
        fields = ['competency', 'mastery_level', 'last_updated']