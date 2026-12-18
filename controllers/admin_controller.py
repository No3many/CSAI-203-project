from flask import Blueprint, render_template
from controllers.auth_controller import admin_required
from repositories.activity_log_repository import ActivityLogRepository
from repositories.user_repository import UserRepository

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/users")
@admin_required
def users_list():
    users = UserRepository().get_all_users()
    return render_template("admin/users.html", users=users)


@admin_bp.route("/logs")
@admin_required
def activity_logs():
    logs = ActivityLogRepository().get_recent_logs()
    return render_template("admin/activity_logs.html", logs=logs)
