from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny
from django.db import connection
from django.core.cache import cache
from django.utils import timezone
import psutil
import os

class HealthCheckView(APIView):
    """Basic health check endpoint."""
    permission_classes = [AllowAny]
    
    def get(self, request):
        return Response({
            'status': 'healthy',
            'timestamp': timezone.now(),
            'version': '1.0.0',
        })

class DetailedHealthCheckView(APIView):
    """Detailed health check with system metrics."""
    permission_classes = [AllowAny]
    
    def get(self, request):
        # Check database connectivity
        db_healthy = True
        try:
            connection.ensure_connection()
        except Exception:
            db_healthy = False
        
        # Check Redis connectivity
        redis_healthy = True
        try:
            cache.set('health_check', 'ok', 30)
            cache.get('health_check')
        except Exception:
            redis_healthy = False
        
        # System metrics
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        return Response({
            'status': 'healthy' if db_healthy and redis_healthy else 'unhealthy',
            'timestamp': timezone.now(),
            'services': {
                'database': 'healthy' if db_healthy else 'unhealthy',
                'redis': 'healthy' if redis_healthy else 'unhealthy',
            },
            'system_metrics': {
                'cpu_usage': f"{psutil.cpu_percent()}%",
                'memory_usage': f"{memory.percent}%",
                'disk_usage': f"{disk.percent}%",
            }
        })

class MetricsView(APIView):
    """Prometheus metrics endpoint."""
    permission_classes = [AllowAny]
    
    def get(self, request):
        from prometheus_client import generate_latest
        metrics = generate_latest()
        return Response(metrics, content_type='text/plain')
