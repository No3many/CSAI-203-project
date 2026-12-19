from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from controllers.auth_controller import admin_required
from repositories.activity_log_repository import ActivityLogRepository
from repositories.user_repository import UserRepository

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/users")
@admin_required
def users_list():
    users = UserRepository().get_all_users()
    return render_template("admin/users.html", users=users)


@admin_bp.route("/users/<int:user_id>/toggle-status", methods=["POST"])
@admin_required
def toggle_user_status(user_id):
    user_repo = UserRepository()
    target_user = user_repo.get_by_id(user_id)

    if target_user is None:
        flash("User not found.")
        return redirect(url_for("admin.users_list"))

    current_admin_id = session.get("user_id")
    if current_admin_id is not None and target_user.id == current_admin_id:
        flash("You cannot deactivate your own account.")
        return redirect(url_for("admin.users_list"))

    if target_user.is_administrator():
        flash("Administrator accounts cannot be deactivated.")
        return redirect(url_for("admin.users_list"))

    new_status = 0 if target_user.is_active_user() else 1
    user_repo.update_active_status(user_id, new_status)

    action = "ACTIVATE_USER" if new_status == 1 else "DEACTIVATE_USER"
    status_text = "Active" if new_status == 1 else "Deactivated"
    ActivityLogRepository().log_action(
        current_admin_id,
        action,
        f'Changed status of user "{target_user.username}" to {status_text}',
    )

    flash(f'User "{target_user.username}" is now {status_text}.')
    return redirect(url_for("admin.users_list"))


@admin_bp.route("/logs")
@admin_required
def activity_logs():
    logs = ActivityLogRepository().get_recent_logs()
    return render_template("admin/activity_logs.html", logs=logs)