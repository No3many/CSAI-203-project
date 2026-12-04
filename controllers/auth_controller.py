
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

from werkzeug.security import generate_password_hash, check_password_hash

from repositories.user_repository import UserRepository
from functools import wraps

# Create Authentication Blueprint
auth_bp = Blueprint("auth", __name__)
# Protect pages that require a logged-in user
def login_required(view_function):

    @wraps(view_function)
    def wrapped_view(*args, **kwargs):

        user_id = session.get("user_id")

        if user_id is None:
            flash("Please login first.")
            return redirect(url_for("auth.login"))

        user_repository = UserRepository()
        user = user_repository.get_by_id(user_id)

        if user is None or not user.is_active_user():
            session.clear()
            flash("Your session is no longer valid. Please login again.")
            return redirect(url_for("auth.login"))

        return view_function(*args, **kwargs)

    return wrapped_view


# Protect pages that require an Administrator
def admin_required(view_function):

    @wraps(view_function)
    def wrapped_view(*args, **kwargs):

        user_id = session.get("user_id")

        if user_id is None:
            flash("Please login first.")
            return redirect(url_for("auth.login"))

        user_repository = UserRepository()
        user = user_repository.get_by_id(user_id)

        if user is None or not user.is_active_user():
            session.clear()
            flash("Your session is no longer valid. Please login again.")
            return redirect(url_for("auth.login"))

        if not user.is_administrator():
            flash("Access denied. Administrator only.")
            return redirect(url_for("home"))

        return view_function(*args, **kwargs)

    return wrapped_view


class AuthController:

    def __init__(self):
        self.user_repository = UserRepository()

    # Register a new user
    def register(self, username, password, confirm_password):

        if not re.fullmatch(r"[A-Za-z0-9_]{3,30}", username):
            return False, "Username must be 3-30 characters."

        if len(password) < 8:
            return False, "Password must be at least 8 characters."
        if password != confirm_password:
            return False, "Passwords do not match."

        existing_user = self.user_repository.get_by_username(username)

        if existing_user is not None:
            return False, "Username already exists."

        password_hash = generate_password_hash(password)

        self.user_repository.create_user(
            username=username,
            password_hash=password_hash,
            role="Regular User"
        )

        return True, "Registration successful."

    # Login an existing user
    def login(self, username, password):

        user = self.user_repository.get_by_username(username)

        if user is None:
            return False, "Invalid username or password."

        if not user.is_active_user():
            return False, "Your account is deactivated."

        if not check_password_hash(user.password_hash, password):
            return False, "Invalid username or password."

        session.clear()
        session["user_id"] = user.id
        session["username"] = user.username
        session["role"] = user.role

        return True, "Login successful."

    # Logout current user
    def logout(self):
        session.clear()
        return True, "Logout successful."


# Create controller object
auth_controller = AuthController()


# Registration Route
@auth_bp.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        success, message = auth_controller.register(username, password, confirm_password)

        flash(message)

        if success:
            return redirect(url_for("auth.login"))

    return render_template("auth/register.html")


# Login Route
@auth_bp.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        success, message = auth_controller.login(username, password)

        flash(message)

        if success:
            return redirect(url_for("home"))

    return render_template("auth/login.html")


# Logout Route
@auth_bp.route("/logout")
def logout():

    auth_controller.logout()

    flash("You have logged out successfully.")

    return redirect(url_for("home"))

