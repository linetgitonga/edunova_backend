from rest_framework import generics, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from apps.core.permissions import IsTeacherOrReadOnly, IsStudentOwner
from .models import User, UserProfile, Class
from .serializers import (
    UserSerializer, UserUpdateSerializer, ClassSerializer,
    StudentListSerializer, UserProfileSerializer
)

class UserProfileView(generics.RetrieveUpdateAPIView):
    """View for user profile management."""
    serializer_class = UserUpdateSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        return self.request.user

class UserViewSet(ModelViewSet):
    """ViewSet for user management."""
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['role', 'is_active']
    search_fields = ['first_name', 'last_name', 'email', 'username']
    ordering_fields = ['date_joined', 'last_name', 'first_name']
    ordering = ['-date_joined']
    
    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return User.objects.select_related('profile').all()
        elif user.role == 'teacher':
            # Teachers can see their students and other teachers
            return User.objects.select_related('profile').filter(
                models.Q(role='student', profile__teachers=user) |
                models.Q(role='teacher') |
                models.Q(id=user.id)
            )
        elif user.role == 'parent':
            # Parents can see their children and their children's teachers
            children = user.get_children()
            teachers = User.objects.filter(
                role='teacher',
                student_profiles__user__in=children
            )
            return User.objects.select_related('profile').filter(
                models.Q(id__in=children) |
                models.Q(id__in=teachers) |
                models.Q(id=user.id)
            )
        else:
            # Students can only see themselves
            return User.objects.select_related('profile').filter(id=user.id)
    
    @action(detail=False, methods=['get'])
    def students(self, request):
        """Get list of students for teachers."""
        if request.user.role not in ['teacher', 'admin']:
            return Response(
                {'error': 'Permission denied'}, 
                status=status.HTTP_403_FORBIDDEN
            )
        
        if request.user.role == 'teacher':
            students = request.user.get_students()
        else:
            students = User.objects.filter(role='student')
        
        serializer = StudentListSerializer(students, many=True)
        return Response(serializer.data)

class ClassViewSet(ModelViewSet):
    """ViewSet for class management."""
    serializer_class = ClassSerializer
    permission_classes = [IsTeacherOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['grade_level', 'academic_year', 'teacher', 'is_active']
    search_fields = ['name', 'description']
    ordering = ['-created_at']
    
    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return Class.objects.select_related('teacher').all()
        elif user.role == 'teacher':
            return Class.objects.select_related('teacher').filter(teacher=user)
        elif user.role == 'parent':
            # Parents can see classes their children are in
            children = user.get_children()
            return Class.objects.select_related('teacher').filter(students__in=children)
        else:
            # Students can see their own classes
            return Class.objects.select_related('teacher').filter(students=user)
