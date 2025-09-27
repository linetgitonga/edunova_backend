from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register('users', views.UserViewSet, basename='user')
router.register('classes', views.ClassViewSet, basename='class')

urlpatterns = [
    path('profile/', views.UserProfileView.as_view(), name='user-profile'),
    path('', include(router.urls)),
]