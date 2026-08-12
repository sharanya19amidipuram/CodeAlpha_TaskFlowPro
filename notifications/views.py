from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .models import Notification


@login_required
def notification_list(request):
    """Display the logged-in user's notifications, newest first."""

    notifications = (
        Notification.objects
        .filter(recipient=request.user)
        .select_related("actor", "task", "task__project")
    )

    context = {
        "notifications": notifications,
    }

    return render(request, "notifications.html", context)


@login_required
def notification_mark_read(request, pk):
    """Mark a single notification as read (POST only)."""

    notification = get_object_or_404(
        Notification,
        pk=pk,
        recipient=request.user,
    )

    if request.method == "POST":
        notification.is_read = True
        notification.save(update_fields=["is_read"])

        messages.success(request, "Notification marked as read.")

    return redirect("notification_list")


@login_required
def notification_mark_all_read(request):
    """Mark all of the user's notifications as read (POST only)."""

    if request.method == "POST":
        updated = (
            Notification.objects
            .filter(recipient=request.user, is_read=False)
            .update(is_read=True)
        )

        plural = "s" if updated != 1 else ""

        messages.success(
            request,
            f"Marked {updated} notification{plural} as read.",
        )

    return redirect("notification_list")


@login_required
def notification_delete(request, pk):
    """Delete a single notification belonging to the user (POST only)."""

    notification = get_object_or_404(
        Notification,
        pk=pk,
        recipient=request.user,
    )

    if request.method == "POST":
        notification.delete()

        messages.success(request, "Notification deleted.")

    return redirect("notification_list")


@login_required
def notification_clear_all(request):
    """Delete all of the user's notifications (POST only)."""

    if request.method == "POST":
        Notification.objects.filter(recipient=request.user).delete()

        messages.success(request, "All notifications cleared.")

    return redirect("notification_list")
