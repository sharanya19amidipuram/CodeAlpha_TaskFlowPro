from django import forms
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm, UserCreationForm
from django.contrib.auth.models import User

from .models import NotificationPreferences, Profile


class CustomUserCreationForm(UserCreationForm):
    """Registration form using Django's built-in User model."""

    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(
            attrs={
                "class": "form-control",
                "placeholder": "you@example.com",
                "autocomplete": "email",
            }
        ),
        label="Email Address",
    )

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].widget.attrs.update(
            {
                "class": "form-control",
                "placeholder": "Choose a username",
                "autocomplete": "username",
            }
        )
        self.fields["password1"].widget.attrs.update(
            {
                "class": "form-control",
                "placeholder": "Create a password",
                "autocomplete": "new-password",
            }
        )
        self.fields["password2"].widget.attrs.update(
            {
                "class": "form-control",
                "placeholder": "Confirm your password",
                "autocomplete": "new-password",
            }
        )
        self.fields["username"].help_text = "Required. 150 characters or fewer. Letters, digits and @/./+/-/_ only."
        self.fields["password1"].help_text = (
            "Your password can't be too similar to your other personal information, "
            "must contain at least 8 characters, can't be a commonly used password, "
            "and can't be entirely numeric."
        )

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
        return user


class LoginForm(AuthenticationForm):
    """Styled login form using Django's built-in AuthenticationForm."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].widget.attrs.update(
            {
                "class": "form-control",
                "placeholder": "Enter your username",
                "autocomplete": "username",
            }
        )
        self.fields["password"].widget.attrs.update(
            {
                "class": "form-control",
                "placeholder": "Enter your password",
                "autocomplete": "current-password",
            }
        )


class UserProfileForm(forms.ModelForm):
    """Form for editing the logged-in user's basic profile info."""

    email = forms.EmailField(
        required=False,
        widget=forms.EmailInput(
            attrs={
                "class": "form-control",
                "placeholder": "you@example.com",
                "autocomplete": "email",
            }
        ),
        label="Email",
    )

    class Meta:
        model = User
        fields = ["first_name", "last_name", "email"]

        widgets = {
            "first_name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Your first name",
                    "autocomplete": "given-name",
                }
            ),
            "last_name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Your last name",
                    "autocomplete": "family-name",
                }
            ),
        }

        labels = {
            "first_name": "First Name",
            "last_name": "Last Name",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["first_name"].required = False
        self.fields["last_name"].required = False

    def clean_email(self):
        email = self.cleaned_data.get("email", "").strip()
        if email:
            # Ensure the email is unique, allowing the current user to keep theirs.
            if (
                User.objects
                .exclude(pk=self.instance.pk)
                .filter(email__iexact=email)
                .exists()
            ):
                raise forms.ValidationError(
                    "This email address is already in use by another account."
                )
        return email


class ProfileForm(forms.ModelForm):
    """Form for editing the logged-in user's profile picture."""

    class Meta:
        model = Profile
        fields = ["avatar"]

        widgets = {
            "avatar": forms.FileInput(
                attrs={
                    "class": "form-control",
                    "accept": "image/*",
                }
            ),
        }

        labels = {
            "avatar": "Profile Picture",
        }


class ChangePasswordForm(PasswordChangeForm):
    """Styled password change form using Django's built-in PasswordChangeForm."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["old_password"].widget.attrs.update(
            {
                "class": "form-control",
                "placeholder": "Enter your current password",
                "autocomplete": "current-password",
            }
        )
        self.fields["new_password1"].widget.attrs.update(
            {
                "class": "form-control",
                "placeholder": "Enter a new password",
                "autocomplete": "new-password",
            }
        )
        self.fields["new_password2"].widget.attrs.update(
            {
                "class": "form-control",
                "placeholder": "Confirm your new password",
                "autocomplete": "new-password",
            }
        )
        self.fields["old_password"].label = "Current Password"
        self.fields["new_password1"].label = "New Password"
        self.fields["new_password2"].label = "Confirm New Password"


class NotificationPreferencesForm(forms.ModelForm):
    """Form for editing the logged-in user's notification preferences."""

    class Meta:
        model = NotificationPreferences
        fields = [
            "email_task_assignment",
            "email_task_comments",
            "email_project_updates",
            "in_app_notifications",
            "desktop_notifications",
        ]

        widgets = {
            "email_task_assignment": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "email_task_comments": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "email_project_updates": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "in_app_notifications": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "desktop_notifications": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

        labels = {
            "email_task_assignment": "Email me when I'm assigned to a task",
            "email_task_comments": "Email me when there's a new comment on my tasks",
            "email_project_updates": "Email me about updates to my projects",
            "in_app_notifications": "Enable in-app notifications",
            "desktop_notifications": "Enable desktop notifications",
        }
