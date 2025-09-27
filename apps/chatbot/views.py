from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from .serializers import AskSerializer, ConversationSerializer
from .models import Conversation
# Stub for AI tutor
class AskView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = AskSerializer(data=request.data)
        if serializer.is_valid():
            question = serializer.data['question']
            # Stub AI response (integrate huggingface or tensorflow in production)
            response_text = f"Stub response to: {question}"
            conversation = Conversation.objects.create(
                user=request.user,
                question=question,
                response=response_text,
                helpful=True  # Stub
            )
            data = {
                'response': response_text,
                'suggested_resources': [],  # Stub
                'follow_up_questions': []  # Stub
            }
            return Response(data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class HistoryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        conversations = Conversation.objects.filter(user=request.user).order_by('-timestamp')
        serializer = ConversationSerializer(conversations, many=True)
        return Response({'conversations': serializer.data})