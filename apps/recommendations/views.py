from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from .serializers import RecommendationSerializer, FeedbackSerializer
# Stub for ML
import random

class NextContentView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        limit = int(request.query_params.get('limit', 10))
        # Stub ML recommendation
        recommendations = [
            {
                'resource_id': random.randint(1, 1000),
                'title': 'Stub Title',
                'resource_type': 'video',
                'confidence_score': round(random.uniform(0.8, 0.95), 2),
                'reason': 'Based on your progress',
                'estimated_duration': random.randint(10, 30),
                'difficulty_level': 'intermediate'
            } for _ in range(limit)
        ]
        data = {
            'recommendations': recommendations,
            'learning_path': {'current_competency': 'MATH.5.NUM.1', 'next_milestone': 'MATH.5.NUM.2', 'progress_percentage': 78, 'estimated_completion': '2024-04-15'}
        }
        return Response(data)

class FeedbackView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = FeedbackSerializer(data=request.data)
        if serializer.is_valid():
            # Save feedback to log or DB stub
            return Response({'success': 'Feedback received'}, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)