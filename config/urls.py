"""EduNova URL Configuration"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework.documentation import include_docs_urls
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),
    
    # API Documentation
    # path('docs/', include_docs_urls(title='EduNova API')),

    path('schema/', SpectacularAPIView.as_view(), name='schema'),
    path('docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),


    
    # API v1
    path('api/v1/', include([
        path('auth/', include('apps.authentication.urls')),
        path('users/', include('apps.users.urls')),
        path('content/', include('apps.content.urls')),
        path('assessments/', include('apps.assessments.urls')),
        path('analytics/', include('apps.analytics.urls')),
        path('recommendations/', include('apps.recommendations.urls')),
        path('chatbot/', include('apps.chatbot.urls')),
    ])),
    
    # LTI Integration
    path('lti/', include('apps.lti.urls')),
    
    # Health Check
    path('health/', include('apps.core.urls')),
]

# Serve media files in development

if settings.DEBUG:
    import debug_toolbar
    urlpatterns += [
        path('__debug__/', include(debug_toolbar.urls)),
    ]


if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
