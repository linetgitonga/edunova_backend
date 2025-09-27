from django.urls import path
from .views import NextContentView, FeedbackView

urlpatterns = [
    path('next-content/', NextContentView.as_view(), name='next_content'),
    path('feedback/', FeedbackView.as_view(), name='feedback'),
]