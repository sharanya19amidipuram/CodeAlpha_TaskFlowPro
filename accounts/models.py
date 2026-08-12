from django.conf import settings
from django.db import models


class Profile(models.Model):
    """Extends Django's built-in User with a profile picture.

    A one-to-one relationship ensures each user has at most one profile.
    """

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )

    avatar = models.ImageField(
        upload_to="avatars/",
        blank=True,
        null=True,
    )

    class Meta:
        verbose_name = "Profile"
        verbose_name_plural = "Profiles"

    def __str__(self):
        return f"{self.user.username}'s profile"


class NotificationPreferences(models.Model):
    """Per-user preferences controlling how notifications are delivered.

    A one-to-one relationship with ``Profile`` means each user has at most
    one set of preferences, created lazily when first accessed.
    """

    profile = models.OneToOneField(
        Profile,
        on_delete=models.CASCADE,
        related_name="notification_preferences",
    )

    email_task_assignment = models.BooleanField(
        default=True,
        verbose_name="Task assignment emails",
    )
    email_task_comments = models.BooleanField(
        default=True,
        verbose_name="New comment emails",
    )
    email_project_updates = models.BooleanField(
        default=True,
        verbose_name="Project update emails",
    )
    in_app_notifications = models.BooleanField(
        default=True,
        verbose_name="In-app notifications",
    )
    desktop_notifications = models.BooleanField(
        default=False,
        verbose_name="Desktop notifications",
    )

    class Meta:
        verbose_name = "Notification Preferences"
        verbose_name_plural = "Notification Preferences"

    def __str__(self):
        return f"{self.profile.user.username}'s notification preferences"

    @classmethod
    def get_or_create_for_profile(cls, profile):
        """Return (preferences, created) for the given profile."""
        return cls.objects.get_or_create(profile=profile)
