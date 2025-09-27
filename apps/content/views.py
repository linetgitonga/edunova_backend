from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from .models import LearningResource, Competency
from .serializers import LearningResourceSerializer, CompetencySerializer
from rest_framework.pagination import PageNumberPagination
from django.db.models import Q

class ResourcesView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        competency_id = request.query_params.get('competency_id')
        resource_type = request.query_params.get('resource_type')
        difficulty_level = request.query_params.get('difficulty_level')
        resources = LearningResource.objects.all()
        if competency_id:
            resources = resources.filter(competencies__id=competency_id)
        if resource_type:
            resources = resources.filter(resource_type=resource_type)
        if difficulty_level:
            resources = resources.filter(difficulty_level=difficulty_level)
        paginator = PageNumberPagination()
        result_page = paginator.paginate_queryset(resources, request)
        serializer = LearningResourceSerializer(result_page, many=True)
        return paginator.get_paginated_response(serializer.data)

    def post(self, request):
        # Assume teacher/admin permission
        if request.user.role not in ['teacher', 'admin']:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        serializer = LearningResourceSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(created_by=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class CompetenciesView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        competencies = Competency.objects.all()
        serializer = CompetencySerializer(competencies, many=True)
        return Response(serializer.data)