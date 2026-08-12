from django.urls import path

from . import views


urlpatterns = [
    # All tasks
    path(
        "",
        views.task_list,
        name="task_list",
    ),

    # Task detail + comments
    path(
        "<int:task_id>/",
        views.task_detail,
        name="task_detail",
    ),

    # Create task inside a project
    path(
        "project/<int:project_id>/create/",
        views.task_create,
        name="task_create",
    ),

    # Edit task
    path(
        "<int:task_id>/edit/",
        views.task_edit,
        name="task_edit",
    ),

    # Delete task
    path(
        "<int:task_id>/delete/",
        views.task_delete,
        name="task_delete",
    ),

    # Edit comment
    path(
        "comment/<int:comment_id>/edit/",
        views.comment_edit,
        name="comment_edit",
    ),

    # Delete comment
    path(
        "comment/<int:comment_id>/delete/",
        views.comment_delete,
        name="comment_delete",
    ),
]