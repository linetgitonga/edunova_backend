from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from .models import User, UserProfile, Class

class UserProfileSerializer(serializers.ModelSerializer):
    """Serializer for user profile."""
    age = serializers.ReadOnlyField()
    
    class Meta:
        model = UserProfile
        fields = [
            'date_of_birth', 'grade_level', 'learning_style', 
            'language_preference', 'avatar', 'bio', 'age',
            'preferred_study_time', 'difficulty_preference'
        ]

class UserSerializer(serializers.ModelSerializer):
    """Serializer for user model."""
    profile = UserProfileSerializer(read_only=True)
    password = serializers.CharField(write_only=True, validators=[validate_password])
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'role', 'is_active', 'date_joined', 'profile'
        ]
        read_only_fields = ['id', 'date_joined']
    
    def create(self, validated_data):
        password = validated_data.pop('password')
        user = User.objects.create(**validated_data)
        user.set_password(password)
        user.save()
        return user

class UserUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating user information."""
    profile = UserProfileSerializer()
    
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'profile']
    
    def update(self, instance, validated_data):
        profile_data = validated_data.pop('profile', {})
        
        # Update user fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        
        # Update profile
        if profile_data:
            profile, created = UserProfile.objects.get_or_create(user=instance)
            for attr, value in profile_data.items():
                setattr(profile, attr, value)
            profile.save()
        
        return instance

class ClassSerializer(serializers.ModelSerializer):
    """Serializer for class model."""
    teacher_name = serializers.CharField(source='teacher.get_full_name', read_only=True)
    student_count = serializers.ReadOnlyField()
    
    class Meta:
        model = Class
        fields = [
            'id', 'name', 'grade_level', 'academic_year', 'teacher',
            'teacher_name', 'description', 'is_active', 'student_count',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

class StudentListSerializer(serializers.ModelSerializer):
    """Serializer for listing students."""
    full_name = serializers.CharField(source='get_full_name', read_only=True)
    grade_level = serializers.CharField(source='profile.grade_level', read_only=True)
    learning_style = serializers.CharField(source='profile.learning_style', read_only=True)
    
    class Meta:
        model = User
        fields = ['id', 'full_name', 'email', 'grade_level', 'learning_style', 'is_active']
