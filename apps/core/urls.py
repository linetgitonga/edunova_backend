from django.urls import path
from . import views

urlpatterns = [
    path('', views.HealthCheckView.as_view(), name='health-check'),
    path('detailed/', views.DetailedHealthCheckView.as_view(), name='detailed-health-check'),
    path('metrics/', views.MetricsView.as_view(), name='metrics'),
]