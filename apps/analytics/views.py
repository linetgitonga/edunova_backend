from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from .models import CompetencyMastery
from apps.users.models import User
from .serializers import CompetencyMasterySerializer

class StudentProgressView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        student_id = request.query_params.get('student_id')
        if student_id and request.user.role not in ['teacher', 'parent', 'admin']:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        student = User.objects.get(id=student_id) if student_id else request.user
        masteries = CompetencyMastery.objects.filter(user=student)
        serializer = CompetencyMasterySerializer(masteries, many=True)
        data = {
            'student': {'id': student.id, 'full_name': f'{student.first_name} {student.last_name}', 'grade_level': student.profile.grade_level},
            'overall_progress': {'mastery_percentage': 78.5, 'completed_assessments': 45, 'total_study_hours': 120.5, 'streak_days': 15},  # Stub
            'competency_breakdown': serializer.data,
            'recent_activities': []  # Stub
        }
        return Response(data)

class ClassOverviewView(APIView):
    permission_classes = [IsAuthenticated]  # Teacher only

    def get(self, request):
        class_id = request.query_params.get('class_id')
        if not class_id:
            return Response({'error': 'class_id required'}, status=status.HTTP_400_BAD_REQUEST)
        # Stub class logic, assume filter by grade_level as class
        students = User.objects.filter(role='student', profile__grade_level=class_id)
        data = {
            'class': {'id': class_id, 'name': f'Grade {class_id}', 'student_count': students.count()},
            'overall_stats': {'average_mastery': 76.3, 'students_on_track': 24, 'students_need_support': 4, 'completion_rate': 89.2},  # Stub
            'competency_heatmap': [],  # Stub
            'struggling_students': []  # Stub
        }
        return Response(data)