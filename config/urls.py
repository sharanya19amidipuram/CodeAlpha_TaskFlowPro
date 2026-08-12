"""
URL configuration for config project.
"""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),

    # Landing Page
    path("", include("accounts.urls")),

    # Project URLs (we'll add them later)
    path("projects/", include("projects.urls")),

# Task URLs (we'll add them later)
    path("tasks/", include("tasks.urls")),

    # Notification URLs
    path("notifications/", include("notifications.urls")),
]

# Media files during development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
