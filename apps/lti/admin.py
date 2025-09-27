from django.contrib import admin
from .models import LTIPlatform, LTIResourceLink, LTILaunch, LTIGradePassback

@admin.register(LTIPlatform)
class LTIPlatformAdmin(admin.ModelAdmin):
    list_display = ['name', 'issuer', 'client_id', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'issuer', 'client_id']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(LTIResourceLink)
class LTIResourceLinkAdmin(admin.ModelAdmin):
    list_display = ['resource_title', 'context_title', 'platform', 'created_at']
    list_filter = ['platform', 'created_at']
    search_fields = ['resource_title', 'context_title', 'resource_link_id']
    raw_id_fields = ['platform']

@admin.register(LTILaunch)
class LTILaunchAdmin(admin.ModelAdmin):
    list_display = ['launch_id', 'user', 'resource_link', 'created_at']
    list_filter = ['is_deep_linking', 'created_at']
    search_fields = ['launch_id', 'user__email']
    raw_id_fields = ['user', 'resource_link']
    readonly_fields = ['launch_data', 'created_at']

@admin.register(LTIGradePassback)
class LTIGradePassbackAdmin(admin.ModelAdmin):
    list_display = ['launch', 'score', 'max_score', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['launch__user__email', 'launch__launch_id']
    raw_id_fields = ['launch']
    readonly_fields = ['response_data', 'created_at']
