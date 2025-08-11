from django.contrib import admin

from notifications.models import Notification


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['user_id', 'message', 'is_read', 'created_at']
    list_filter = ["created_at"]
    ordering = ["-created_at"]

