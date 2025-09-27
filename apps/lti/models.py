from django.db import models
from django.contrib.auth import get_user_model
from apps.core.models import TimestampedModel
import json

User = get_user_model()

class LTIPlatform(TimestampedModel):
    """LTI Platform (Open edX instance) configuration."""
    
    name = models.CharField(max_length=200)
    issuer = models.URLField(unique=True)
    client_id = models.CharField(max_length=255)
    auth_login_url = models.URLField()
    auth_token_url = models.URLField()
    key_set_url = models.URLField()
    private_key_file = models.CharField(max_length=500)
    public_key = models.TextField()
    deployment_ids = models.JSONField(default=list)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'lti_platforms'
        verbose_name = 'LTI Platform'
        verbose_name_plural = 'LTI Platforms'
    
    def __str__(self):
        return f"{self.name} ({self.issuer})"

class LTIResourceLink(TimestampedModel):
    """LTI Resource Link representing a course component."""
    
    resource_link_id = models.CharField(max_length=255)
    platform = models.ForeignKey(LTIPlatform, on_delete=models.CASCADE)
    context_id = models.CharField(max_length=255)  # Course ID
    context_title = models.CharField(max_length=500, blank=True)
    resource_title = models.CharField(max_length=500, blank=True)
    resource_description = models.TextField(blank=True)
    custom_parameters = models.JSONField(default=dict)
    
    class Meta:
        db_table = 'lti_resource_links'
        unique_together = ['resource_link_id', 'platform', 'context_id']
        verbose_name = 'LTI Resource Link'
        verbose_name_plural = 'LTI Resource Links'
    
    def __str__(self):
        return f"{self.resource_title} - {self.context_title}"

class LTILaunch(TimestampedModel):
    """Record of LTI launch sessions."""
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    resource_link = models.ForeignKey(LTIResourceLink, on_delete=models.CASCADE)
    launch_id = models.CharField(max_length=255, unique=True)
    launch_data = models.JSONField()
    roles = models.JSONField(default=list)
    session_key = models.CharField(max_length=255, blank=True)
    is_deep_linking = models.BooleanField(default=False)
    
    class Meta:
        db_table = 'lti_launches'
        verbose_name = 'LTI Launch'
        verbose_name_plural = 'LTI Launches'
    
    def __str__(self):
        return f"Launch {self.launch_id} - {self.user.email}"
    
    def has_role(self, role):
        """Check if user has specific LTI role."""
        return role in self.roles

class LTIGradePassback(TimestampedModel):
    """Track grade passbacks to LTI platform."""
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('success', 'Success'),
        ('failed', 'Failed'),
    ]
    
    launch = models.ForeignKey(LTILaunch, on_delete=models.CASCADE)
    score = models.FloatField()
    max_score = models.FloatField()
    activity_progress = models.CharField(max_length=50, default='Completed')
    grading_progress = models.CharField(max_length=50, default='FullyGraded')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    response_data = models.JSONField(null=True, blank=True)
    error_message = models.TextField(blank=True)
    
    class Meta:
        db_table = 'lti_grade_passbacks'
        verbose_name = 'LTI Grade Passback'
        verbose_name_plural = 'LTI Grade Passbacks'
    
    def __str__(self):
        return f"Grade {self.score}/{self.max_score} - {self.launch.user.email}"
