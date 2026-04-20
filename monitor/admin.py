from django.contrib import admin

from .models import CheckLog, MonitoredSite


@admin.register(MonitoredSite)
class MonitoredSiteAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "url",
        "is_active",
        "last_status",
        "last_status_code",
        "last_response_time",
        "consecutive_failures",
        "is_alerting",
        "last_checked_at",
    )
    list_filter = ("is_active", "is_alerting", "last_status")
    search_fields = ("name", "url")


@admin.register(CheckLog)
class CheckLogAdmin(admin.ModelAdmin):
    list_display = ("site", "status_label", "status_code", "response_time", "checked_at")
    list_filter = ("status_label", "is_up", "checked_at")
    search_fields = ("site__name", "site__url", "error_message")

# Register your models here.
