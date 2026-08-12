from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from tasks.models import Task

from .forms import ProjectForm
from .models import Project


@login_required
def dashboard(request):
    """Render the TaskFlowPro dashboard with statistics and overview."""

    user = request.user
    today = timezone.localdate()

    projects = user.projects.all()

    tasks = (
        Task.objects
        .filter(project__owner=user)
        .select_related("project", "assigned_to")
    )

    total_tasks = tasks.count()

    completed_tasks = tasks.filter(
        status=Task.Status.DONE
    ).count()

    in_progress_tasks = tasks.filter(
        status=Task.Status.IN_PROGRESS
    ).count()

    pending_tasks = tasks.exclude(
        status=Task.Status.DONE
    ).count()

    to_do_tasks = tasks.filter(
        status=Task.Status.TO_DO
    ).count()

    # Completion percentage
    completion_percentage = (
        round((completed_tasks / total_tasks) * 100)
        if total_tasks
        else 0
    )

    # Upcoming deadlines
    upcoming_deadlines = (
        tasks
        .filter(
            due_date__isnull=False,
            due_date__gte=today,
        )
        .exclude(
            status=Task.Status.DONE
        )
        .order_by("due_date")[:5]
    )

    # Overdue tasks
    overdue_tasks = (
        tasks
        .filter(
            due_date__isnull=False,
            due_date__lt=today,
        )
        .exclude(
            status=Task.Status.DONE
        )
        .count()
    )

    # Recent projects
    recent_projects = (
        projects
        .order_by("-created_at")[:5]
    )

    # Recent task activity
    recent_activity = (
        tasks
        .order_by("-updated_at")[:5]
    )

    context = {
        "total_projects": projects.count(),
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "in_progress_tasks": in_progress_tasks,
        "pending_tasks": pending_tasks,
        "to_do_tasks": to_do_tasks,
        "completion_percentage": completion_percentage,
        "upcoming_deadlines": upcoming_deadlines,
        "overdue_tasks": overdue_tasks,
        "recent_projects": recent_projects,
        "recent_activity": recent_activity,
    }

    return render(
        request,
        "dashboard.html",
        context,
    )


@login_required
def project_create(request):
    """Create a new project for the logged-in user."""

    if request.method == "POST":
        form = ProjectForm(request.POST)

        if form.is_valid():
            project = form.save(commit=False)
            project.owner = request.user
            project.save()

            messages.success(
                request,
                f'Project "{project.title}" was created successfully!',
            )

            return redirect("dashboard")

    else:
        form = ProjectForm()

    context = {
        "form": form,
    }

    return render(
        request,
        "create_project.html",
        context,
    )


@login_required
def project_list(request):
    """
    Display projects owned by the logged-in user.

    Supports optional search using the q GET parameter.
    """

    q = request.GET.get("q", "").strip()

    projects = (
        Project.objects
        .filter(owner=request.user)
        .annotate(num_tasks=Count("tasks"))
        .order_by("-created_at")
    )

    if q:
        projects = projects.filter(
            Q(title__icontains=q)
            | Q(description__icontains=q)
        )

    context = {
        "projects": projects,
        "q": q,
    }

    return render(
        request,
        "projects.html",
        context,
    )


@login_required
def project_edit(request, pk):
    """Edit an existing project owned by the logged-in user."""

    project = get_object_or_404(
        Project,
        pk=pk,
        owner=request.user,
    )

    if request.method == "POST":
        form = ProjectForm(
            request.POST,
            instance=project,
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                f'Project "{project.title}" was updated successfully!',
            )

            return redirect("project_list")

    else:
        form = ProjectForm(
            instance=project,
        )

    context = {
        "form": form,
        "project": project,
    }

    return render(
        request,
        "edit_project.html",
        context,
    )


@login_required
def project_delete(request, pk):
    """Delete an existing project owned by the logged-in user."""

    project = get_object_or_404(
        Project,
        pk=pk,
        owner=request.user,
    )

    if request.method == "POST":
        project_title = project.title

        project.delete()

        messages.success(
            request,
            f'Project "{project_title}" was deleted successfully!',
        )

        return redirect("project_list")

    context = {
        "project": project,
    }

    return render(
        request,
        "delete_project.html",
        context,
    )