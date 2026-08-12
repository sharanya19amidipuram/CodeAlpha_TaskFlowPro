from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from notifications.models import Notification
from projects.models import Project

from .forms import CommentForm, TaskForm
from .models import Activity, Comment, Task


User = get_user_model()


def _notify_assignment(task, actor):
    """
    Create an assignment notification for a task's assignee.

    No notification is created when:
    - The task has no assignee.
    - The assignee is the person making the change.
    """

    assignee = task.assigned_to

    if assignee is None or assignee == actor:
        return

    Notification.objects.create(
        recipient=assignee,
        actor=actor,
        notification_type=Notification.Type.ASSIGNMENT,
        task=task,
        verb="assigned you to",
        message=(
            f'You were assigned to task "{task.title}" '
            f'in "{task.project.title}".'
        ),
    )


def _notify_comment_commented(comment, task):
    """
    Notify the task's assignee and project owner when
    a new comment is added.

    The person who wrote the comment is never notified.
    """

    recipients = set()

    # Add task assignee
    if task.assigned_to_id:
        recipients.add(task.assigned_to_id)

    # Add project owner
    if task.project.owner_id:
        recipients.add(task.project.owner_id)

    # Remove the comment author
    recipients.discard(comment.user.id)

    for recipient_id in recipients:
        Notification.objects.create(
            recipient_id=recipient_id,
            actor=comment.user,
            notification_type=Notification.Type.COMMENT,
            task=task,
            verb="commented on",
            message=(
                f'{comment.user.username} commented on '
                f'task "{task.title}".'
            ),
        )


def _create_activity(task, user, action, description):
    """
    Create a task activity record.

    This helper keeps activity creation consistent
    throughout the task views.
    """

    Activity.objects.create(
        task=task,
        user=user,
        action=action,
        description=description,
    )


@login_required
def task_list(request):
    """
    Display all tasks belonging to projects owned by
    the logged-in user.

    Supports:
    - Search
    - Status filtering
    - Priority filtering
    - Assigned user filtering
    - Project filtering
    - Due date filtering
    """

    tasks = (
        Task.objects
        .filter(project__owner=request.user)
        .select_related("project", "assigned_to")
        .order_by("-created_at")
    )

    # -------------------------------------------------
    # Read filter values
    # -------------------------------------------------

    q = request.GET.get("q", "").strip()
    status = request.GET.get("status", "")
    priority = request.GET.get("priority", "")
    assigned = request.GET.get("assigned", "")
    project_id = request.GET.get("project", "")
    due_from = request.GET.get("due_from", "")
    due_to = request.GET.get("due_to", "")

    # -------------------------------------------------
    # Search
    # -------------------------------------------------

    if q:
        tasks = tasks.filter(
            Q(title__icontains=q)
            | Q(description__icontains=q)
        )

    # -------------------------------------------------
    # Status filter
    # -------------------------------------------------

    if status in Task.Status.values:
        tasks = tasks.filter(status=status)

    # -------------------------------------------------
    # Priority filter
    # -------------------------------------------------

    if priority in Task.Priority.values:
        tasks = tasks.filter(priority=priority)

    # -------------------------------------------------
    # Assigned user filter
    # -------------------------------------------------

    if assigned == "unassigned":
        tasks = tasks.filter(
            assigned_to__isnull=True
        )

    elif assigned.isdigit():
        tasks = tasks.filter(
            assigned_to_id=int(assigned)
        )

    # -------------------------------------------------
    # Project filter
    # -------------------------------------------------

    if project_id.isdigit():
        tasks = tasks.filter(
            project_id=int(project_id)
        )

    # -------------------------------------------------
    # Due date filters
    # -------------------------------------------------

    if due_from:
        tasks = tasks.filter(
            due_date__gte=due_from
        )

    if due_to:
        tasks = tasks.filter(
            due_date__lte=due_to
        )

    # -------------------------------------------------
    # Projects for dropdown
    # -------------------------------------------------

    projects = (
        Project.objects
        .filter(owner=request.user)
        .order_by("title")
    )

    # -------------------------------------------------
    # Users for Assigned To dropdown
    # -------------------------------------------------

    assignable_users = (
        User.objects
        .filter(
            Q(pk=request.user.pk)
            | Q(
                assigned_tasks__project__owner=request.user
            )
        )
        .distinct()
        .order_by("username")
    )

    # -------------------------------------------------
    # Preserve filters in template
    # -------------------------------------------------

    filters = {
        "q": q,
        "status": status,
        "priority": priority,
        "assigned": assigned,
        "project": project_id,
        "due_from": due_from,
        "due_to": due_to,
    }

    context = {
        "tasks": tasks,
        "projects": projects,
        "assignable_users": assignable_users,
        "status_choices": Task.Status.choices,
        "priority_choices": Task.Priority.choices,
        "filters": filters,
    }

    return render(
        request,
        "tasks.html",
        context,
    )


@login_required
def task_create(request, project_id):
    """
    Create a new task inside a project owned by
    the logged-in user.
    """

    project = get_object_or_404(
        Project,
        pk=project_id,
        owner=request.user,
    )

    if request.method == "POST":
        form = TaskForm(request.POST)

        if form.is_valid():
            task = form.save(commit=False)

            task.project = project
            task.save()

            # Notify assignee
            _notify_assignment(
                task,
                request.user,
            )

            # Record activity
            _create_activity(
                task=task,
                user=request.user,
                action=Activity.Action.CREATED,
                description=(
                    f'{request.user.username} created '
                    f'task "{task.title}".'
                ),
            )

            messages.success(
                request,
                f'Task "{task.title}" was created successfully!',
            )

            return redirect("project_list")

    else:
        form = TaskForm()

    context = {
        "form": form,
        "project": project,
    }

    return render(
        request,
        "create_task.html",
        context,
    )


@login_required
def task_edit(request, task_id):
    """
    Edit a task belonging to a project owned by
    the logged-in user.

    Records activity for:
    - General updates
    - Assignee changes
    - Status changes
    - Priority changes
    """

    task = get_object_or_404(
        Task,
        pk=task_id,
        project__owner=request.user,
    )

    # Store previous values before editing
    previous_assignee_id = task.assigned_to_id
    previous_status = task.status
    previous_priority = task.priority

    if request.method == "POST":
        form = TaskForm(
            request.POST,
            instance=task,
        )

        if form.is_valid():

            task = form.save()

            # -----------------------------------------
            # Assignment change
            # -----------------------------------------

            if task.assigned_to_id != previous_assignee_id:

                _notify_assignment(
                    task,
                    request.user,
                )

                if task.assigned_to:
                    assigned_username = task.assigned_to.username

                    _create_activity(
                        task=task,
                        user=request.user,
                        action=Activity.Action.ASSIGNED,
                        description=(
                            f'{request.user.username} assigned '
                            f'task "{task.title}" to '
                            f'{assigned_username}.'
                        ),
                    )

                else:
                    _create_activity(
                        task=task,
                        user=request.user,
                        action=Activity.Action.ASSIGNED,
                        description=(
                            f'{request.user.username} removed '
                            f'the assignment from task '
                            f'"{task.title}".'
                        ),
                    )

            # -----------------------------------------
            # Status change
            # -----------------------------------------

            if task.status != previous_status:

                old_status = dict(
                    Task.Status.choices
                ).get(
                    previous_status,
                    previous_status,
                )

                new_status = dict(
                    Task.Status.choices
                ).get(
                    task.status,
                    task.status,
                )

                _create_activity(
                    task=task,
                    user=request.user,
                    action=Activity.Action.STATUS_CHANGED,
                    description=(
                        f'{request.user.username} changed '
                        f'the status of task "{task.title}" '
                        f'from "{old_status}" to "{new_status}".'
                    ),
                )

            # -----------------------------------------
            # Priority change
            # -----------------------------------------

            if task.priority != previous_priority:

                old_priority = dict(
                    Task.Priority.choices
                ).get(
                    previous_priority,
                    previous_priority,
                )

                new_priority = dict(
                    Task.Priority.choices
                ).get(
                    task.priority,
                    task.priority,
                )

                _create_activity(
                    task=task,
                    user=request.user,
                    action=Activity.Action.PRIORITY_CHANGED,
                    description=(
                        f'{request.user.username} changed '
                        f'the priority of task "{task.title}" '
                        f'from "{old_priority}" to "{new_priority}".'
                    ),
                )

            # -----------------------------------------
            # General update
            # -----------------------------------------

            if (
                task.status == previous_status
                and task.priority == previous_priority
                and task.assigned_to_id == previous_assignee_id
            ):
                _create_activity(
                    task=task,
                    user=request.user,
                    action=Activity.Action.UPDATED,
                    description=(
                        f'{request.user.username} updated '
                        f'task "{task.title}".'
                    ),
                )

            messages.success(
                request,
                f'Task "{task.title}" was updated successfully!',
            )

            return redirect(
                "task_list"
            )

    else:
        form = TaskForm(
            instance=task
        )

    context = {
        "form": form,
        "task": task,
        "project": task.project,
    }

    return render(
        request,
        "edit_task.html",
        context,
    )


@login_required
def task_delete(request, task_id):
    """
    Delete a task belonging to a project owned by
    the logged-in user.
    """

    task = get_object_or_404(
        Task,
        pk=task_id,
        project__owner=request.user,
    )

    if request.method == "POST":

        task_title = task.title

        # Record deletion activity before deleting task.
        # Note: this activity will also be deleted because
        # Activity has CASCADE behavior with Task.
        #
        # The record is intentionally created here so the
        # action logic remains consistent.

        _create_activity(
            task=task,
            user=request.user,
            action=Activity.Action.UPDATED,
            description=(
                f'{request.user.username} deleted '
                f'task "{task_title}".'
            ),
        )

        task.delete()

        messages.success(
            request,
            f'Task "{task_title}" was deleted successfully!',
        )

        return redirect(
            "task_list"
        )

    context = {
        "task": task,
    }

    return render(
        request,
        "delete_task.html",
        context,
    )


@login_required
def task_detail(request, task_id):
    """
    Display a task's details, comments and activity history.

    Only the owner of the task's project can view
    the task.

    Handles:
    - Viewing task details
    - Adding comments
    - Displaying activity history
    """

    task = get_object_or_404(
        Task,
        pk=task_id,
        project__owner=request.user,
    )

    # -------------------------------------------------
    # Get comments
    # -------------------------------------------------

    comments = (
        task.comments
        .select_related("user")
        .all()
    )

    # -------------------------------------------------
    # Get activity history
    # -------------------------------------------------

    activities = (
        task.activities
        .select_related("user")
        .all()
    )

    # -------------------------------------------------
    # Add new comment
    # -------------------------------------------------

    if request.method == "POST":

        form = CommentForm(request.POST)

        if form.is_valid():

            comment = form.save(
                commit=False
            )

            comment.task = task
            comment.user = request.user

            comment.save()

            # Notify relevant users
            _notify_comment_commented(
                comment,
                task,
            )

            # Record activity
            _create_activity(
                task=task,
                user=request.user,
                action=Activity.Action.COMMENTED,
                description=(
                    f'{request.user.username} commented '
                    f'on task "{task.title}".'
                ),
            )

            messages.success(
                request,
                "Your comment was added successfully!",
            )

            return redirect(
                "task_detail",
                task_id=task.pk,
            )

    else:
        form = CommentForm()

    context = {
        "task": task,
        "comments": comments,
        "activities": activities,
        "form": form,
    }

    return render(
        request,
        "task_detail.html",
        context,
    )


@login_required
def comment_delete(request, comment_id):
    """
    Delete one of the logged-in user's own comments.

    Users can only delete comments that:
    - Belong to them.
    - Belong to a task inside their own project.
    """

    comment = get_object_or_404(
        Comment,
        pk=comment_id,
        user=request.user,
        task__project__owner=request.user,
    )

    if request.method == "POST":

        task_id = comment.task.pk
        task = comment.task
        task_title = task.title

        # Record activity before deleting the comment
        _create_activity(
            task=task,
            user=request.user,
            action=Activity.Action.COMMENT_DELETED,
            description=(
                f'{request.user.username} deleted '
                f'a comment from task "{task_title}".'
            ),
        )

        comment.delete()

        messages.success(
            request,
            "Your comment was deleted successfully!",
        )

        return redirect(
            "task_detail",
            task_id=task_id,
        )

    return redirect(
        "task_detail",
        task_id=comment.task.pk,
    )
@login_required
def comment_edit(request, comment_id):
    """
    Edit one of the logged-in user's own comments.

    Users can only edit comments that:
    - Belong to them.
    - Belong to a task inside their own project.
    """

    comment = get_object_or_404(
        Comment,
        pk=comment_id,
        user=request.user,
        task__project__owner=request.user,
    )

    task = comment.task

    if request.method == "POST":
        form = CommentForm(
            request.POST,
            instance=comment,
        )

        if form.is_valid():
            comment = form.save()

            # Record activity
            _create_activity(
                task=task,
                user=request.user,
                action=Activity.Action.COMMENTED,
                description=(
                    f'{request.user.username} edited '
                    f'a comment on task "{task.title}".'
                ),
            )

            messages.success(
                request,
                "Your comment was updated successfully!",
            )

            return redirect(
                "task_detail",
                task_id=task.pk,
            )

    else:
        form = CommentForm(
            instance=comment
        )

    context = {
        "task": task,
        "comment": comment,
        "form": form,
    }

    return render(
        request,
        "edit_comment.html",
        context,
    )