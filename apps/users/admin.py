from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, UserProfile, Class

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['email', 'username', 'first_name', 'last_name', 'role', 'is_active', 'date_joined']
    list_filter = ['role', 'is_active', 'date_joined']
    search_fields = ['email', 'username', 'first_name', 'last_name']
    ordering = ['-date_joined']
    
    fieldsets = BaseUserAdmin.fieldsets + (
        ('EduNova Fields', {
            'fields': ('role', 'openedx_user_id'),
        }),
    )
    
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('EduNova Fields', {
            'fields': ('email', 'role'),
        }),
    )

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'grade_level', 'learning_style', 'language_preference', 'created_at']
    list_filter = ['grade_level', 'learning_style', 'language_preference']
    search_fields = ['user__first_name', 'user__last_name', 'user__email']
    raw_id_fields = ['user', 'teachers', 'parents']

@admin.register(Class)
class ClassAdmin(admin.ModelAdmin):
    list_display = ['name', 'grade_level', 'teacher', 'student_count', 'academic_year', 'is_active']
    list_filter = ['grade_level', 'academic_year', 'is_active']
    search_fields = ['name', 'description']
    filter_horizontal = ['students']
    raw_id_fields = ['teacher']