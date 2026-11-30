from django.contrib import admin
from .models import Profile

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'department_role', 'created_at', 'has_avatar')
    search_fields = ('user__username', 'user__email', 'department_role', 'bio')
    list_filter = ('department_role', 'created_at')

    def has_avatar(self, obj):
        return bool(obj.profile_image)
    has_avatar.boolean = True
    has_avatar.short_description = 'Avatar Set'
