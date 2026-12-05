"""Task routes (Member 2): create task, view tasks, view task details,
and task ownership."""

from datetime import datetime

from flask import (
    Blueprint,
    session,
    request,
    render_template,
    redirect,
    url_for,
    flash
)

from controllers.auth_controller import login_required
from repositories.task_repository import TaskRepository

# Create Task Blueprint
task_bp = Blueprint("tasks", __name__)

PRIORITIES = ("Low", "Medium", "High")


class TaskController:

    def __init__(self):
        self.task_repository = TaskRepository()

    # Validate the form and create a task for this user
    def create_task(self, user_id, title, description, due_date,
                    priority, category_id):

        if not title:
            return False, "Title is required."

        if len(title) > 150:
            return False, "Title must be at most 150 characters."

        if due_date:
            try:
                datetime.strptime(due_date, "%Y-%m-%d")
            except ValueError:
                return False, "Due date is not valid."
        else:
            due_date = None

        if priority not in PRIORITIES:
            return False, "Please choose a valid priority."

        # Category is optional, but it must belong to the same user
        if category_id:
            if not category_id.isdigit() or not \
                    self.task_repository.category_belongs_to_user(
                        int(category_id), user_id):
                return False, "Invalid category."
            category_id = int(category_id)
        else:
            category_id = None

        self.task_repository.create_task(
            creator_id=user_id,
            title=title,
            description=description or None,
            due_date=due_date,
            priority=priority,
            category_id=category_id
        )

        return True, "Task created successfully."

    # Tasks of the current user only
    def get_user_tasks(self, user_id):
        return self.task_repository.get_tasks_by_creator(user_id)

    # Returns the task only if it belongs to this user (FR-21)
    def get_task_for_user(self, task_id, user_id):

        task = self.task_repository.get_by_id(task_id)

        if task is None or not task.belongs_to(user_id):
            return None

        return task

    def get_categories(self, user_id):
        return self.task_repository.get_user_categories(user_id)


# Create controller object
task_controller = TaskController()


# Task List Route
@task_bp.route("/tasks")
@login_required
def list_tasks():

    tasks = task_controller.get_user_tasks(session["user_id"])

    return render_template("tasks/list.html", tasks=tasks)


# Create Task Route
@task_bp.route("/tasks/new", methods=["GET", "POST"])
@login_required
def create_task():

    user_id = session["user_id"]

    if request.method == "POST":

        success, message = task_controller.create_task(
            user_id=user_id,
            title=request.form.get("title", "").strip(),
            description=request.form.get("description", "").strip(),
            due_date=request.form.get("due_date", "").strip(),
            priority=request.form.get("priority", ""),
            category_id=request.form.get("category_id", "").strip()
        )

        flash(message)

        if success:
            return redirect(url_for("tasks.list_tasks"))

    return render_template(
        "tasks/create.html",
        categories=task_controller.get_categories(user_id),
        priorities=PRIORITIES,
        form=request.form
    )


# Task Details Route
@task_bp.route("/tasks/<int:task_id>")
@login_required
def task_details(task_id):

    task = task_controller.get_task_for_user(task_id, session["user_id"])

    # Same message whether the task is missing or belongs to someone else,
    # so changing the ID in the URL reveals nothing.
    if task is None:
        flash("Task not found.")
        return redirect(url_for("tasks.list_tasks"))

    return render_template("tasks/details.html", task=task)
