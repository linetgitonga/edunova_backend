from rest_framework import serializers
from .models import Competency, LearningResource

class CompetencySerializer(serializers.ModelSerializer):
    class Meta:
        model = Competency
        fields = '__all__'

class LearningResourceSerializer(serializers.ModelSerializer):
    competencies = CompetencySerializer(many=True)

    class Meta:
        model = LearningResource
        fields = '__all__'

    def create(self, validated_data):
        competencies_data = validated_data.pop('competencies', [])
        resource = LearningResource.objects.create(**validated_data)
        resource.competencies.set(competencies_data)
        return resource