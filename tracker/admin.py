from django.contrib import admin
from .models import SleepLog


@admin.register(SleepLog)
class SleepLogAdmin(admin.ModelAdmin):
    list_display = ("user", "start_time", "end_time", "duration_hours", "quality")
    list_filter = ("quality", "start_time")
    search_fields = ("user__email", "notes")
