from .models import Notification


def notifications(request):
    """Expose the user's unread notification count site-wide.

    Provides ``unread_notifications_count`` for the sidebar bell badge.
    """

    count = 0

    if request.user.is_authenticated:
        count = (
            Notification.objects
            .filter(recipient=request.user, is_read=False)
            .count()
        )

    return {
        "unread_notifications_count": count,
    }
