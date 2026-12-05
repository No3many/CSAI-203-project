"""Controller routes for editing, updating status/due date, and deleting tasks."""

from flask import (
    Blueprint,
    abort,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from controllers.auth_controller import login_required
from repositories.task_repository import TaskRepository

task_write_bp = Blueprint("task_write", __name__, url_prefix="/tasks")
task_repository = TaskRepository()


def _redirect_after_action(fallback_task_id=None):
    """Redirect to task list if Member 2's blueprint is registered, otherwise fallback safely."""
    if "task_read.list_tasks" in current_app.view_functions:
        return redirect(url_for("task_read.list_tasks"))
    if fallback_task_id is not None:
        return redirect(url_for("task_write.edit_task", task_id=fallback_task_id))
    return redirect(url_for("home"))


@task_write_bp.route("/<int:task_id>/edit", methods=["GET", "POST"])
@login_required
def edit_task(task_id):
    current_user_id = session.get("user_id")
    task = task_repository.get_task_by_id(task_id)

    if task is None:
        abort(404)
    if task.creator_id != current_user_id:
        abort(403)

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        status = request.form.get("status", "Pending").strip()
        due_date = request.form.get("due_date", "").strip()

        if not title:
            flash("Task title is required.")
            return render_template("tasks/task_form.html", task=task, mode="edit")

        try:
            task_repository.update_task(
                task_id=task_id,
                creator_id=current_user_id,
                title=title,
                description=description,
                status=status,
                due_date=due_date,
            )
            flash("Task updated successfully.")
            return _redirect_after_action(fallback_task_id=task_id)
        except ValueError as err:
            flash(str(err))

    return render_template("tasks/task_form.html", task=task, mode="edit")


@task_write_bp.route("/<int:task_id>/status", methods=["POST"])
@login_required
def update_status(task_id):
    current_user_id = session.get("user_id")
    task = task_repository.get_task_by_id(task_id)

    if task is None:
        abort(404)
    if task.creator_id != current_user_id:
        abort(403)

    new_status = request.form.get("status", "").strip()
    try:
        task_repository.update_task_status(task_id, current_user_id, new_status)
        flash("Task status updated.")
    except ValueError as err:
        flash(str(err))

    return _redirect_after_action(fallback_task_id=task_id)


@task_write_bp.route("/<int:task_id>/due-date", methods=["POST"])
@login_required
def update_due_date(task_id):
    current_user_id = session.get("user_id")
    task = task_repository.get_task_by_id(task_id)

    if task is None:
        abort(404)
    if task.creator_id != current_user_id:
        abort(403)

    new_due_date = request.form.get("due_date", "").strip()
    task_repository.update_task_due_date(task_id, current_user_id, new_due_date)
    flash("Due date updated.")
    return _redirect_after_action(fallback_task_id=task_id)


@task_write_bp.route("/<int:task_id>/delete", methods=["POST"])
@login_required
def delete_task(task_id):
    current_user_id = session.get("user_id")
    task = task_repository.get_task_by_id(task_id)

    if task is None:
        abort(404)
    if task.creator_id != current_user_id:
        abort(403)

    task_repository.delete_task(task_id, current_user_id)
    flash("Task deleted successfully.")
    return _redirect_after_action()