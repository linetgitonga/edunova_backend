from django.urls import path
from .views import ResourcesView, CompetenciesView

urlpatterns = [
    path('resources/', ResourcesView.as_view(), name='resources'),
    path('competencies/', CompetenciesView.as_view(), name='competencies'),
]