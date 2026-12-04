"""Administrator routes for user management."""

from flask import Blueprint, render_template

from controllers.auth_controller import admin_required
from repositories.user_repository import UserRepository


admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/users")
@admin_required
def users_list():
    user_repository = UserRepository()
    users = user_repository.get_all_users()

    return render_template("admin/users.html", users=users)