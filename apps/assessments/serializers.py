from rest_framework import serializers
from .models import Quiz, Question, QuizAttempt
from apps.content.serializers import CompetencySerializer

class QuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Question
        fields = ['id', 'text', 'question_type', 'options']

class QuizSerializer(serializers.ModelSerializer):
    competency = CompetencySerializer()

    class Meta:
        model = Quiz
        fields = '__all__'

class QuizAttemptSerializer(serializers.ModelSerializer):
    quiz = QuizSerializer()
    current_question = QuestionSerializer()  # Stub, would be dynamic

    class Meta:
        model = QuizAttempt
        fields = ['id', 'quiz', 'started_at', 'expires_at', 'current_question']

class AnswerSerializer(serializers.Serializer):
    question_id = serializers.IntegerField()
    selected_option = serializers.CharField()
    response_time = serializers.FloatField()

class ResultsSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuizAttempt
        fields = ['id', 'quiz', 'score', 'max_score', 'percentage', 'completed_at', 'duration_minutes']  # Add recommendations stub