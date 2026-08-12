from django.conf import settings
from django.db import models


class Notification(models.Model):
    """An in-app notification delivered to a user.

    Used to notify users about task assignments and new comments.
    """

    class Type(models.TextChoices):
        ASSIGNMENT = "assignment", "Task Assignment"
        COMMENT = "comment", "New Comment"

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications",
    )

    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="notifications_sent",
        null=True,
        blank=True,
    )

    notification_type = models.CharField(
        max_length=20,
        choices=Type.choices,
    )

    task = models.ForeignKey(
        "tasks.Task",
        on_delete=models.CASCADE,
        related_name="task_notifications",
        null=True,
        blank=True,
    )

    verb = models.CharField(max_length=50)
    message = models.TextField(blank=True)

    is_read = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Notification"
        verbose_name_plural = "Notifications"

    def __str__(self):
        return f"{self.recipient} - {self.verb}"

    @property
    def type_icon(self):
        """Map a notification type to a Bootstrap icon class."""
        return {
            self.Type.ASSIGNMENT: "bi-person-plus",
            self.Type.COMMENT: "bi-chat-dots",
        }.get(self.notification_type, "bi-bell")
