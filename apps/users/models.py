from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TimestampedModel
from apps.core.validators import validate_learning_style, validate_grade_level

class User(AbstractUser):
    """Extended user model with role-based access."""
    
    ROLE_CHOICES = [
        ('student', _('Student')),
        ('teacher', _('Teacher')),
        ('parent', _('Parent')),
        ('admin', _('Administrator')),
    ]
    
    email = models.EmailField(_('Email address'), unique=True)
    role = models.CharField(_('Role'), max_length=20, choices=ROLE_CHOICES)
    openedx_user_id = models.CharField(_('Open edX User ID'), max_length=255, blank=True)
    is_active = models.BooleanField(_('Active'), default=True)
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'role']
    
    class Meta:
        db_table = 'users'
        verbose_name = _('User')
        verbose_name_plural = _('Users')
    
    def __str__(self):
        return f"{self.get_full_name()} ({self.email})"
    
    def get_students(self):
        """Get students assigned to this teacher."""
        if self.role == 'teacher':
            return User.objects.filter(
                role='student',
                profile__teachers=self
            )
        return User.objects.none()
    
    def get_children(self):
        """Get children for this parent."""
        if self.role == 'parent':
            return User.objects.filter(
                role='student',
                profile__parents=self
            )
        return User.objects.none()

class UserProfile(TimestampedModel):
    """Extended user profile with learning preferences."""
    
    LEARNING_STYLES = [
        ('visual', _('Visual')),
        ('auditory', _('Auditory')),
        ('kinesthetic', _('Kinesthetic')),
        ('reading_writing', _('Reading/Writing')),
    ]
    
    LANGUAGE_CHOICES = [
        ('en', _('English')),
        ('sw', _('Kiswahili')),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    date_of_birth = models.DateField(_('Date of Birth'), null=True, blank=True)
    grade_level = models.CharField(
        _('Grade Level'), 
        max_length=20, 
        validators=[validate_grade_level],
        blank=True
    )
    learning_style = models.CharField(
        _('Learning Style'), 
        max_length=20, 
        choices=LEARNING_STYLES,
        validators=[validate_learning_style],
        default='visual'
    )
    language_preference = models.CharField(
        _('Language Preference'), 
        max_length=5, 
        choices=LANGUAGE_CHOICES,
        default='en'
    )
    avatar = models.ImageField(_('Avatar'), upload_to='avatars/', blank=True)
    bio = models.TextField(_('Biography'), blank=True)
    
    # Relationships
    teachers = models.ManyToManyField(
        User,
        related_name='student_profiles',
        limit_choices_to={'role': 'teacher'},
        blank=True
    )
    parents = models.ManyToManyField(
        User,
        related_name='child_profiles',
        limit_choices_to={'role': 'parent'},
        blank=True
    )
    
    # Learning preferences
    preferred_study_time = models.TimeField(_('Preferred Study Time'), null=True, blank=True)
    difficulty_preference = models.CharField(
        _('Difficulty Preference'),
        max_length=20,
        choices=[
            ('easy', _('Easy')),
            ('medium', _('Medium')),
            ('hard', _('Hard')),
            ('adaptive', _('Adaptive'))
        ],
        default='adaptive'
    )
    
    class Meta:
        db_table = 'user_profiles'
        verbose_name = _('User Profile')
        verbose_name_plural = _('User Profiles')
    
    def __str__(self):
        return f"{self.user.get_full_name()}'s Profile"
    
    @property
    def age(self):
        """Calculate user's age."""
        if self.date_of_birth:
            from django.utils import timezone
            today = timezone.now().date()
            return today.year - self.date_of_birth.year - (
                (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day)
            )
        return None

class Class(TimestampedModel):
    """Class/Classroom model."""
    
    name = models.CharField(_('Class Name'), max_length=100)
    grade_level = models.CharField(
        _('Grade Level'), 
        max_length=20,
        validators=[validate_grade_level]
    )
    academic_year = models.CharField(_('Academic Year'), max_length=20)
    teacher = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        limit_choices_to={'role': 'teacher'},
        related_name='classes'
    )
    students = models.ManyToManyField(
        User,
        limit_choices_to={'role': 'student'},
        related_name='student_classes',
        blank=True
    )
    description = models.TextField(_('Description'), blank=True)
    is_active = models.BooleanField(_('Active'), default=True)
    
    class Meta:
        db_table = 'classes'
        verbose_name = _('Class')
        verbose_name_plural = _('Classes')
        unique_together = ['name', 'academic_year']
    
    def __str__(self):
        return f"{self.name} ({self.academic_year})"
    
    @property
    def student_count(self):
        return self.students.count()
