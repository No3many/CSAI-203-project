from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for
from controllers.auth_controller import login_required
from repositories.task_repository import TaskRepository

task_write_bp = Blueprint("task_write", __name__, url_prefix="/tasks")
task_repository = TaskRepository()

VALID_STATUSES = ("Pending", "In Progress", "Completed")
VALID_PRIORITIES = ("Low", "Medium", "High")


@task_write_bp.route("/<int:task_id>/edit", methods=["GET", "POST"])
@login_required
def edit_task(task_id):
    user_id = session.get("user_id")
    task = task_repository.get_task_by_id(task_id)

    if task is None:
        abort(404)
    if not task.belongs_to(user_id):
        abort(403)

    categories = task_repository.get_user_categories(user_id)

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        status = request.form.get("status", "Pending").strip()
        due_date = request.form.get("due_date", "").strip()
        priority = request.form.get("priority", task.priority or "Medium").strip()
        raw_cat = request.form.get("category_id", "").strip()

        if not title:
            flash("Task title is required.")
            return render_template("tasks/task_form.html", task=task, categories=categories)

        if status not in VALID_STATUSES:
            flash("Invalid task status.")
            return render_template("tasks/task_form.html", task=task, categories=categories)

        if priority not in VALID_PRIORITIES:
            flash("Invalid task priority.")
            return render_template("tasks/task_form.html", task=task, categories=categories)

        category_id = None
        if raw_cat:
            if not raw_cat.isdigit() or not task_repository.category_belongs_to_user(int(raw_cat), user_id):
                flash("Invalid category.")
                return render_template("tasks/task_form.html", task=task, categories=categories)
            category_id = int(raw_cat)

        task_repository.update_task(
            task_id=task_id,
            creator_id=user_id,
            title=title,
            description=description,
            status=status,
            due_date=due_date,
            priority=priority,
            category_id=category_id,
        )
        flash("Task updated successfully.")
        return redirect(url_for("tasks.list_tasks"))

    return render_template("tasks/task_form.html", task=task, categories=categories)


@task_write_bp.route("/<int:task_id>/status", methods=["POST"])
@login_required
def update_status(task_id):
    user_id = session.get("user_id")
    task = task_repository.get_task_by_id(task_id)

    if task is None:
        abort(404)
    if not task.belongs_to(user_id):
        abort(403)

    new_status = request.form.get("status", "").strip()
    if new_status not in VALID_STATUSES:
        flash("Invalid task status.")
    else:
        task_repository.update_task_status(task_id, user_id, new_status)
        flash("Task status updated.")

    return redirect(request.referrer or url_for("tasks.list_tasks"))


@task_write_bp.route("/<int:task_id>/due-date", methods=["POST"])
@login_required
def update_due_date(task_id):
    user_id = session.get("user_id")
    task = task_repository.get_task_by_id(task_id)

    if task is None:
        abort(404)
    if not task.belongs_to(user_id):
        abort(403)

    new_due_date = request.form.get("due_date", "").strip()
    task_repository.update_task_due_date(task_id, user_id, new_due_date)
    flash("Due date updated.")
    return redirect(request.referrer or url_for("tasks.list_tasks"))


@task_write_bp.route("/<int:task_id>/delete", methods=["POST"])
@login_required
def delete_task(task_id):
    user_id = session.get("user_id")
    task = task_repository.get_task_by_id(task_id)

    if task is None:
        abort(404)
    if not task.belongs_to(user_id):
        abort(403)

    task_repository.delete_task(task_id, user_id)
    flash("Task deleted successfully.")
    return redirect(url_for("tasks.list_tasks"))