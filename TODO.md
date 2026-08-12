# TaskFlowPro — Dashboard Statistics & Overview

## Plan
Enhance the dashboard with professional statistics and overview sections without
breaking existing functionality or styling. Add total projects/tasks, completed,
pending/in-progress, to-do, overdue, completion progress, upcoming deadlines,
recent activity, and recent projects. Keep the existing theme and responsiveness.

## Implementation Steps
- [x] 1. Update `projects/views.py` — add in_progress/to_do/overdue counts, completion %, upcoming deadlines, recent activity.
- [x] 2. Update `templates/dashboard.html` — add second stat row, completion progress bar, upcoming deadlines, recent activity, recent projects.
- [x] 3. Run `python manage.py check` to validate.
- [x] 4. Run server and manually verify dashboard + existing flows.

---

# TaskFlowPro — Settings Feature

## Plan
Add a Settings page accessible from the sidebar with account settings,
notification preferences, and password change functionality. Sync all
placeholder "Settings" sidebar links to the new `settings` URL. Preserve all
existing functionality, models, URL names, styling, and features.

## Implementation Steps
- [x] 1. Add `NotificationPreferences` model to `accounts/models.py`.
- [x] 2. Add `ChangePasswordForm` and `NotificationPreferencesForm` to `accounts/forms.py`.
- [x] 3. Add `settings` view to `accounts/views.py` (account, notifications, password).
- [x] 4. Add `settings/` URL to `accounts/urls.py`.
- [x] 5. Register `NotificationPreferences` in `accounts/admin.py`.
- [x] 6. Create `templates/settings.html` (Account Settings, Notification Preferences, Change Password).
- [x] 7. Wire up "Settings" sidebar links to `{% url 'settings' %}` in all authenticated templates.
- [x] 8. Run `makemigrations`, `migrate`, and `python manage.py check`.
- [x] 9. Run server and manually verify settings page + existing flows.

---

# TaskFlowPro — Search & Filtering Feature

## Plan
Add search and filtering to the Tasks and Projects pages without breaking
existing functionality (models, URL names, Task Details, Comments, Edit/Delete,
User Profile, UI/responsive design).

## Implementation Steps
- [x] 1. Update `tasks/views.py` — add search + status/priority/assigned/due-date/project filtering to `task_list`.
- [x] 2. Update `projects/views.py` — add project search to `project_list`.
- [x] 3. Update `templates/tasks.html` — add filter/search form + Clear Filters, preserving UI.
- [x] 4. Update `templates/projects.html` — add search bar + Clear Filters, preserving UI.
- [x] 5. Run `python manage.py check` to validate.
- [x] 6. Run server and manually verify all features (search/filter/clear + existing flows).

---

# TaskFlowPro — Notifications Feature

## Plan
Add an in-app notification system: task assignment + new comment notifications,
unread/read status, unread count badge, mark-as-read, clear-all, and delete.
Preserve all existing functionality, models, URL names, styling, Search &
Filtering, Task Details, Comments, and User Profile.

## Implementation Steps
- [x] 1. Create `notifications` app (models, views, urls, admin, apps, migrations).
- [x] 2. Register app + context processor in `config/settings.py`.
- [x] 3. Mount `notifications.urls` in `config/urls.py`.
- [x] 4. Add notification triggers in `tasks/views.py` (task_create, task_edit, comment posting).
- [x] 5. Create `templates/notifications.html`.
- [x] 6. Add Notifications bell + badge to sidebars (tasks, projects, task_detail, dashboard).
- [x] 7. Run `makemigrations`, `migrate`, and `python manage.py check`.
- [x] 8. Manually verify assignment/comment notifications, read/clear/delete, and existing flows.
