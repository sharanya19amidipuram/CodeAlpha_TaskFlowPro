from django.contrib import messages
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.shortcuts import redirect, render

from .forms import (
    ChangePasswordForm,
    CustomUserCreationForm,
    NotificationPreferencesForm,
    ProfileForm,
    UserProfileForm,
)
from .models import NotificationPreferences, Profile


def index(request):
    """Render the TaskFlowPro landing page."""
    return render(request, "index.html")


def register(request):
    """Handle new user registration."""
    if request.user.is_authenticated:
        return redirect("index")

    if request.method == "POST":
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(
                request,
                "Your account was created successfully. Please log in.",
            )
            return redirect("login")
    else:
        form = CustomUserCreationForm()

    return render(request, "register.html", {"form": form})


def login_view(request):
    """Handle user login."""
    if request.user.is_authenticated:
        return redirect("index")

    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get("username")
            password = form.cleaned_data.get("password")
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                next_url = request.POST.get("next")
                messages.success(request, f"Welcome back, {user.username}!")
                if next_url:
                    return redirect(next_url)
                return redirect("index")
        else:
            messages.error(
                request,
                "Invalid username or password. Please try again.",
            )
    else:
        form = AuthenticationForm(request)

    next_url = request.GET.get("next", "")
    return render(request, "login.html", {"form": form, "next": next_url})


def logout_view(request):
    """Log out the current user and redirect to the landing page."""
    logout(request)
    messages.success(request, "You have been logged out successfully.")
    return redirect("index")


@login_required
def profile(request):
    """Display and edit the logged-in user's own profile."""

    user = request.user
    profile, _ = Profile.objects.get_or_create(user=user)

    if request.method == "POST":
        user_form = UserProfileForm(request.POST, instance=user)
        profile_form = ProfileForm(
            request.POST,
            request.FILES,
            instance=profile,
        )

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()

            messages.success(
                request,
                "Your profile was updated successfully!",
            )

            return redirect("profile")

    else:
        user_form = UserProfileForm(instance=user)
        profile_form = ProfileForm(instance=profile)

    context = {
        "user_form": user_form,
        "profile_form": profile_form,
        "profile": profile,
    }

    return render(request, "profile.html", context)


@login_required
def settings(request):
    """Display and save the logged-in user's settings.

    Handles three separate forms on a single page, each identified by a
    hidden action field:
      - ``account``   : first name, last name, email (UserProfileForm).
      - ``notifications`` : notification preferences (NotificationPreferencesForm).
      - ``password``  : change the user's password (ChangePasswordForm).
    """

    user = request.user
    profile, _ = Profile.objects.get_or_create(user=user)
    preferences, _ = NotificationPreferences.get_or_create_for_profile(profile)

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "account":
            account_form = UserProfileForm(request.POST, instance=user)
            notification_form = NotificationPreferencesForm(instance=preferences)
            password_form = ChangePasswordForm(user)

            if account_form.is_valid():
                account_form.save()
                messages.success(
                    request,
                    "Your account settings were updated successfully!",
                )
                return redirect("settings")

        elif action == "notifications":
            notification_form = NotificationPreferencesForm(
                request.POST,
                instance=preferences,
            )
            account_form = UserProfileForm(instance=user)
            password_form = ChangePasswordForm(user)

            if notification_form.is_valid():
                notification_form.save()
                messages.success(
                    request,
                    "Your notification preferences were updated successfully!",
                )
                return redirect("settings")

        elif action == "password":
            password_form = ChangePasswordForm(user, request.POST)
            account_form = UserProfileForm(instance=user)
            notification_form = NotificationPreferencesForm(instance=preferences)

            if password_form.is_valid():
                password_form.save()
                update_session_auth_hash(request, user)
                messages.success(
                    request,
                    "Your password was changed successfully!",
                )
                return redirect("settings")

        else:
            account_form = UserProfileForm(instance=user)
            notification_form = NotificationPreferencesForm(instance=preferences)
            password_form = ChangePasswordForm(user)

    else:
        account_form = UserProfileForm(instance=user)
        notification_form = NotificationPreferencesForm(instance=preferences)
        password_form = ChangePasswordForm(user)

    context = {
        "account_form": account_form,
        "notification_form": notification_form,
        "password_form": password_form,
        "profile": profile,
    }

    return render(request, "settings.html", context)
