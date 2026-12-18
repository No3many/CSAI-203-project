
import re

from flask import (
    Blueprint,
    session,
    request,
    render_template,
    redirect,
    url_for,
    flash
)

from werkzeug.security import generate_password_hash

from controllers.auth_controller import login_required
from repositories.user_repository import UserRepository


# Create Profile Blueprint
profile_bp = Blueprint("profile", __name__)

user_repository = UserRepository()


# View and update user profile
@profile_bp.route("/profile", methods=["GET", "POST"])
@login_required
def manage_profile():

    user_id = session.get("user_id")
    user = user_repository.get_by_id(user_id)

    if request.method == "POST":

        # Users are not allowed to change their role
        if "role" in request.form:
            flash("You are not allowed to change your role.")
            return redirect(url_for("profile.manage_profile"))

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        # Validate username
        if not re.fullmatch(r"[A-Za-z0-9_]{3,30}", username):
            flash("Username must be 3-30 characters.")
            return redirect(url_for("profile.manage_profile"))

        # Check if username belongs to another user
        existing_user = user_repository.get_by_username(username)

        if existing_user is not None and existing_user.id != user_id:
            flash("Username already exists.")
            return redirect(url_for("profile.manage_profile"))

        # Validate optional password change
        password_hash = None

        if password:
            if len(password) < 8:
                flash("Password must be at least 8 characters.")
                return redirect(url_for("profile.manage_profile"))

            if password != confirm_password:
                flash("Passwords do not match.")
                return redirect(url_for("profile.manage_profile"))

            password_hash = generate_password_hash(password)

        # Update profile
        user_repository.update_profile(
            user_id=user_id,
            username=username,
            password_hash=password_hash
        )

        # Update username stored in session
        session["username"] = username

        flash("Profile updated successfully.")
        return redirect(url_for("profile.manage_profile"))

    return render_template("profile.html", user=user)
