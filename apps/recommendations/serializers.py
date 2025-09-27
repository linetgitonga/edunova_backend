from rest_framework import serializers

class RecommendationSerializer(serializers.Serializer):
    resource_id = serializers.IntegerField()
    title = serializers.CharField()
    resource_type = serializers.CharField()
    confidence_score = serializers.FloatField()
    reason = serializers.CharField()
    estimated_duration = serializers.IntegerField()
    difficulty_level = serializers.CharField()

class FeedbackSerializer(serializers.Serializer):
    resource_id = serializers.IntegerField()
    feedback_type = serializers.CharField()
    rating = serializers.IntegerField()
    comment = serializers.CharField(required=False)