
from datetime import datetime
import csv
import io

from flask import (
    Blueprint,
    session,
    request,
    render_template,
    redirect,
    url_for,
    flash,
    Response,
)

from controllers.auth_controller import login_required
from controllers.organization_controller import organization_controller
from repositories.task_repository import TaskRepository


task_bp = Blueprint("tasks", __name__)

PRIORITIES = ("Low", "Medium", "High")


class TaskController:

    def __init__(self):
        self.task_repository = TaskRepository()

    def create_task(self, user_id, title, description, due_date, priority, category_id):
        if not title:
            return False, "Title is required."

        if len(title) > 150:
            return False, "Title must be at most 150 characters."

        if not due_date:
            return False, "Due date is required."

        try:
            datetime.strptime(due_date, "%Y-%m-%d")
        except ValueError:
            return False, "Due date is not valid."

        if priority not in PRIORITIES:
            return False, "Please choose a valid priority."

        if category_id:
            if not category_id.isdigit() or not self.task_repository.category_belongs_to_user(
                int(category_id), user_id
            ):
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
            category_id=category_id,
        )

        return True, "Task created successfully."

    def get_user_tasks(self, user_id):
        return self.task_repository.get_tasks_by_creator(user_id)

    def get_task_for_user(self, task_id, user_id):
        task = self.task_repository.get_by_id(task_id)

        if task is None or not task.belongs_to(user_id):
            return None

        return task

    def get_categories(self, user_id):
        return self.task_repository.get_user_categories(user_id)

    def get_statistics(self, user_id):
        return self.task_repository.get_task_statistics(user_id)


task_controller = TaskController()


@task_bp.route("/tasks")
@login_required
def list_tasks():
    user_id = session["user_id"]

    tasks = organization_controller.filter_tasks(
        user_id=user_id,
        query=request.args.get("q", ""),
        status=request.args.get("status", "All"),
        category_id=request.args.get("category_id", "All"),
        priority=request.args.get("priority", "All"),
        sort_by=request.args.get("sort_by", "due_date"),
    )

    categories = organization_controller.get_categories(user_id)

    return render_template(
        "tasks/list.html",
        tasks=tasks,
        categories=categories
    )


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
            category_id=request.form.get("category_id", "").strip(),
        )

        flash(message)

        if success:
            return redirect(url_for("tasks.list_tasks"))

    return render_template(
        "tasks/create.html",
        categories=task_controller.get_categories(user_id),
        priorities=PRIORITIES,
        form=request.form,
    )


@task_bp.route("/tasks/<int:task_id>")
@login_required
def task_details(task_id):
    task = task_controller.get_task_for_user(
        task_id,
        session["user_id"]
    )

    if task is None:
        flash("Task not found.")
        return redirect(url_for("tasks.list_tasks"))

    return render_template("tasks/details.html", task=task)


# Dashboard route from the remote branch
@task_bp.route("/dashboard")
@login_required
def dashboard():
    stats = task_controller.get_statistics(session["user_id"])
    return render_template("tasks/dashboard.html", stats=stats)


# FR-24: Export user's tasks to CSV
@task_bp.route("/tasks/export")
@login_required
def export_tasks():
    user_id = session["user_id"]
    tasks = task_controller.get_user_tasks(user_id)

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        "ID", "Title", "Description", "Status",
        "Priority", "Due Date", "Category"
    ])

    for task in tasks:
        writer.writerow([
            task.id,
            task.title,
            task.description,
            task.status,
            task.priority,
            task.due_date,
            task.category_name
        ])

    response = Response(output.getvalue(), mimetype="text/csv")
    response.headers["Content-Disposition"] = (
        "attachment; filename=tasks.csv"
    )

    return response
