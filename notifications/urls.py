from django.urls import path

from . import views


urlpatterns = [
    # Notification list
    path("", views.notification_list, name="notification_list"),

    # Mark a single notification as read
    path(
        "<int:pk>/read/",
        views.notification_mark_read,
        name="notification_mark_read",
    ),

    # Mark all notifications as read
    path(
        "mark-all-read/",
        views.notification_mark_all_read,
        name="notification_mark_all_read",
    ),

    # Delete a single notification
    path(
        "<int:pk>/delete/",
        views.notification_delete,
        name="notification_delete",
    ),

    # Clear all notifications
    path(
        "clear-all/",
        views.notification_clear_all,
        name="notification_clear_all",
    ),
]
