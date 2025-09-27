from django.core.exceptions import ValidationError
import re

def validate_competency_code(value):
    """Validate CBC competency code format."""
    pattern = r'^[A-Z]{2,4}\.\d+\.[A-Z]{2,5}\.\d+$'
    if not re.match(pattern, value):
        raise ValidationError('Invalid competency code format. Expected: SUBJ.GRADE.STRAND.OUTCOME (e.g., MATH.5.NUM.1)')

def validate_learning_style(value):
    """Validate learning style."""
    valid_styles = ['visual', 'auditory', 'kinesthetic', 'reading_writing']
    if value not in valid_styles:
        raise ValidationError(f'Invalid learning style. Must be one of: {", ".join(valid_styles)}')

def validate_grade_level(value):
    """Validate grade level format."""
    valid_grades = [f'Grade {i}' for i in range(1, 13)] + ['Pre-Primary 1', 'Pre-Primary 2']
    if value not in valid_grades:
        raise ValidationError('Invalid grade level.')

def validate_file_size(value):
    """Validate uploaded file size (max 10MB)."""
    limit = 10 * 1024 * 1024  # 10MB
    if value.size > limit:
        raise ValidationError('File too large. Size should not exceed 10MB.')

def validate_resource_type(value):
    """Validate resource type."""
    valid_types = ['video', 'audio', 'document', 'interactive', 'quiz', 'game']
    if value not in valid_types:
        raise ValidationError(f'Invalid resource type. Must be one of: {", ".join(valid_types)}')
