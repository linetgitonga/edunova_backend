from django.db import models
from django.contrib.auth import get_user_model
from apps.core.models import TimestampedModel
from apps.core.validators import (
    validate_competency_code, validate_resource_type, 
    validate_file_size, validate_grade_level
)

User = get_user_model()

class Subject(TimestampedModel):
    """Subject model for organizing competencies."""
    
    code = models.CharField(max_length=10, unique=True)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    color = models.CharField(max_length=7, default='#3498db')  # Hex color
    is_active = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'subjects'
        ordering = ['name']
    
    def __str__(self):
        return f"{self.code} - {self.name}"

class Competency(TimestampedModel):
    """CBC Competency model."""
    
    STRANDS = [
        ('NUM', 'Numbers'),
        ('ALG', 'Algebra'),
        ('GEO', 'Geometry'),
        ('MEAS', 'Measurement'),
        ('STAT', 'Statistics'),
        ('READ', 'Reading'),
        ('WRITE', 'Writing'),
        ('SPEAK', 'Speaking'),
        ('LISTEN', 'Listening'),
    ]
    
    code = models.CharField(
        max_length=50, 
        unique=True, 
        validators=[validate_competency_code]
    )
    name = models.CharField(max_length=200)
    description = models.TextField()
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='competencies')
    grade_level = models.CharField(
        max_length=20,
        validators=[validate_grade_level]
    )
    strand = models.CharField(max_length=10, choices=STRANDS)
    learning_outcomes = models.JSONField(default=list)
    prerequisites = models.ManyToManyField(
        'self',
        symmetrical=False,
        related_name='dependent_competencies',
        blank=True
    )
    difficulty_level = models.IntegerField(default=1, choices=[(i, i) for i in range(1, 6)])
    is_active = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'competencies'
        ordering = ['code']
        indexes = [
            models.Index(fields=['subject', 'grade_level']),
            models.Index(fields=['strand', 'difficulty_level']),
        ]
    
    def __str__(self):
        return f"{self.code} - {self.name}"
    
    @property
    def subject_code(self):
        return self.code.split('.')[0]
    
    @property
    def grade_number(self):
        return self.code.split('.')[1]
    
    @property
    def strand_code(self):
        return self.code.split('.')[2]
    
    @property
    def outcome_number(self):
        return self.code.split('.')[3]

class LearningResource(TimestampedModel):
    """Learning resource model."""
    
    RESOURCE_TYPES = [
        ('video', 'Video'),
        ('audio', 'Audio'),
        ('document', 'Document'),
        ('interactive', 'Interactive'),
        ('quiz', 'Quiz'),
        ('game', 'Game'),
        ('simulation', 'Simulation'),
    ]
    
    DIFFICULTY_LEVELS = [
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
    ]
    
    title = models.CharField(max_length=200)
    description = models.TextField()
    resource_type = models.CharField(
        max_length=20,
        choices=RESOURCE_TYPES,
        validators=[validate_resource_type]
    )
    difficulty_level = models.CharField(
        max_length=20,
        choices=DIFFICULTY_LEVELS,
        validators=[validate_resource_type]
    )
    competencies = models.ManyToManyField(Competency)
    media_url = models.URLField(blank=True)
    thumbnail_url = models.URLField(blank=True)
    duration_minutes = models.IntegerField(default=0)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)