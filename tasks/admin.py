from django.contrib import admin
from .models import Task, Comment


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "project",
        "assigned_to",
        "priority",
        "status",
        "due_date",
    )
    list_filter = ("status", "priority")
    search_fields = ("title", "project__title")


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("user", "task", "created_at")
    search_fields = ("user__username", "task__title")