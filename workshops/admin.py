from django.contrib import admin
from .models import Workshop

@admin.register(Workshop)
class WorkshopAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'speaker_name',
        'session_date',
        'start_time',
        'end_time',
        'venue',
        'seat_limit',
        'status',
        'created_by'
    )
    search_fields = (
        'title',
        'speaker_name',
        'speaker_email',
        'venue',
        'description',
        'created_by__username'
    )
    list_filter = (
        'status',
        'session_date',
        'venue'
    )
    date_hierarchy = 'session_date'
    ordering = ('session_date', 'start_time')
