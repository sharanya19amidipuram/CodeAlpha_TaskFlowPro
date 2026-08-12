from django.contrib import admin

from .models import NotificationPreferences, Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "avatar")
    search_fields = ("user__username", "user__email")


@admin.register(NotificationPreferences)
class NotificationPreferencesAdmin(admin.ModelAdmin):
    list_display = (
        "profile",
        "email_task_assignment",
        "email_task_comments",
        "email_project_updates",
        "in_app_notifications",
        "desktop_notifications",
    )
    search_fields = ("profile__user__username", "profile__user__email")
