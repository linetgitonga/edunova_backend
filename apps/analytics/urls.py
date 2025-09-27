from django.urls import path
from .views import StudentProgressView, ClassOverviewView

urlpatterns = [
    path('student-progress/', StudentProgressView.as_view(), name='student_progress'),
    path('class-overview/', ClassOverviewView.as_view(), name='class_overview'),
]