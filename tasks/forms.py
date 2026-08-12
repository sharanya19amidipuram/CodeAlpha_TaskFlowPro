from django import forms
from django.contrib.auth import get_user_model

from .models import Comment, Task


User = get_user_model()


class TaskForm(forms.ModelForm):
    """Form for creating tasks within a project."""

    class Meta:
        model = Task

        fields = [
            "title",
            "description",
            "status",
            "priority",
            "assigned_to",
            "due_date",
        ]

        widgets = {
            "title": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "e.g. Design the landing page",
                    "autocomplete": "off",
                    "maxlength": 200,
                }
            ),
            "description": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "placeholder": (
                        "Describe the task, its goals, and any "
                        "important context..."
                    ),
                    "rows": 4,
                }
            ),
            "status": forms.Select(
                attrs={
                    "class": "form-select",
                }
            ),
            "priority": forms.Select(
                attrs={
                    "class": "form-select",
                }
            ),
            "assigned_to": forms.Select(
                attrs={
                    "class": "form-select",
                }
            ),
            "due_date": forms.DateInput(
                attrs={
                    "class": "form-control",
                    "type": "date",
                }
            ),
        }

        labels = {
            "title": "Task Title",
            "description": "Description",
            "status": "Status",
            "priority": "Priority",
            "assigned_to": "Assigned To",
            "due_date": "Due Date",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["description"].required = False
        self.fields["assigned_to"].required = False
        self.fields["due_date"].required = False

        self.fields["assigned_to"].queryset = User.objects.all()
        self.fields["assigned_to"].empty_label = "Unassigned"


class CommentForm(forms.ModelForm):
    """Form for adding a comment to a task."""

    class Meta:
        model = Comment

        fields = [
            "content",
        ]

        widgets = {
            "content": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "placeholder": "Write a comment...",
                    "rows": 3,
                }
            ),
        }

        labels = {
            "content": "Add a Comment",
        }
