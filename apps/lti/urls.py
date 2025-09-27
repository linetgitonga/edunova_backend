from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.LTILoginView.as_view(), name='lti-login'),
    path('launch/', views.LTILaunchView.as_view(), name='lti-launch'),
    path('.well-known/jwks/', views.LTIJWKSView.as_view(), name='lti-jwks'),
    path('grade-passback/', views.LTIGradePassbackView.as_view(), name='lti-grade-passback'),
]