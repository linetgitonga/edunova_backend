from rest_framework import serializers
from .models import Conversation

class AskSerializer(serializers.Serializer):
    question = serializers.CharField()
    context = serializers.DictField(required=False)

class ConversationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Conversation
        fields = ['id', 'timestamp', 'question', 'response', 'helpful']