# Technical Documentation — Task Management System (CSAI 203)

This document is for developers. It explains how the project is organized, how the database is designed, how the main parts interact, and how to run, test, and extend the system.

## 1. Technology Stack

| Part | Technology |
|---|---|
| Language | Python 3.11 |
| Web framework | Flask 3 (Blueprints + Jinja2 templates) |
| Database | SQLite (`database/task_management.db`) |
| Password security | Werkzeug (`generate_password_hash` / `check_password_hash`) |
| Tests | `unittest` + Flask `test_client()` |
| Container | Docker (`python:3.11-slim`) |
| CI | GitHub Actions (`.github/workflows/ci.yml`) |

## 2. Architecture

The project follows **MVC** with a **Repository** layer:

```text
Browser  →  Controller (Flask route)  →  Repository (SQL)  →  SQLite
                 ↓
              View (Jinja2 template)
```

- **Models** (`models/`): plain Python classes representing entities (`User`, `Task`, `ActivityLog`).
- **Views** (`views/templates/`, `views/static/`): HTML templates and CSS.
- **Controllers** (`controllers/`): handle requests, validate inputs, enforce authentication/role/ownership checks, and return responses.
- **Repositories** (`repositories/`): contain all SQL queries, organized one repository per entity.
- **Database** (`database/`): connection helper, schema, and seed data.

Controllers and templates never contain SQL; all database access goes through repositories.

## 3. Project Structure

```text
CSAI-203-project/
├── app.py                      Application factory: create_app() (auto-initializes DB)
├── config.py                   SECRET_KEY and database path
├── requirements.txt
├── Dockerfile
├── README.md
├── .github/workflows/ci.yml    GitHub Actions workflow
├── controllers/
│   ├── auth_controller.py          register, login, logout, login_required, admin_required
│   ├── profile_controller.py       view/update username and password (blocks role change)
│   ├── task_controller.py          task list (search/filter/sort), create, details, dashboard
│   ├── task_write_controller.py    edit, change status, change due date, delete
│   ├── organization_controller.py  categories and task filtering
│   └── admin_controller.py         users list, activate/deactivate users, activity logs
├── models/                     user.py, task.py, activity_log.py
├── repositories/
│   ├── user_repository.py
│   ├── task_repository.py
│   ├── category_repository.py
│   ├── priority_repository.py
│   └── activity_log_repository.py
├── database/                   db.py, schema.sql, seed.py
├── views/
│   ├── templates/
│   │   ├── base.html
│   │   ├── home.html
│   │   ├── profile.html
│   │   ├── auth/               login.html, register.html
│   │   ├── tasks/              list.html, create.html, details.html, task_form.html, dashboard.html
│   │   ├── categories/         list.html
│   │   └── admin/              users.html, activity_logs.html
│   └── static/css/style.css
├── tests/
│   ├── test_tasks.py
│   ├── test_task_write.py
│   ├── test_dashboard.py
│   ├── test_organization_admin.py
│   └── test_auth_profile.py
└── docs/
    └── technical_documentation.md
```

## 4. Database Design

SQLite runs with `PRAGMA foreign_keys = ON` (enabled on every connection in `database/db.py`). The schema is defined in `database/schema.sql`, and tables are created automatically on app startup by calling `initialize_database()` inside `create_app()`.

### `users`
| Column | Type | Notes |
|---|---|---|
| id | INTEGER PK | auto increment |
| username | TEXT | unique, 3–30 characters, letters/digits/underscore only |
| password_hash | TEXT | hashed password via Werkzeug |
| role | TEXT | `'Regular User'` (default) or `'Administrator'` |
| is_active | INTEGER | `1` = active, `0` = deactivated |
| created_at | DATETIME | default current timestamp |

### `categories`
`id`, `user_id` (FK → `users`, `ON DELETE CASCADE`), `name`, `description`. Categories belong to one user.

### `tasks`
`id`, `creator_id` (FK → `users`, CASCADE), `assignee_id` (FK → `users`, SET NULL), `category_id` (FK → `categories`, SET NULL), `title`, `description`, `status` (`Pending` / `In Progress` / `Completed`), `due_date`, `priority` (`Low` / `Medium` / `High`), `created_at`.

### `activity_logs`
`id`, `user_id` (FK → `users`, CASCADE), `action`, `details`, `timestamp`.

### Relationships & Design Notes
- One user owns many tasks, categories, and activity logs.
- Deleting a category keeps its tasks (their `category_id` becomes `NULL`).
- Deleting a user cascades to their tasks, categories, and activity logs.
- **Due dates:** `tasks.due_date` is nullable at the schema level, while both the UI forms and server-side controllers (`task_controller.py` and `task_write_controller.py`) require a valid `YYYY-MM-DD` due date.
- **Priorities:** instead of a separate `priorities` table, priority is stored directly in `tasks.priority` with a `CHECK` constraint, and allowed levels (`Low`, `Medium`, `High`) are defined in `repositories/priority_repository.py`.
- **Account deactivation (`FR-19`):** administrators activate/deactivate accounts rather than permanently deleting them, preserving task history and activity log integrity.

## 5. Routes

| URL | Method | Access | Purpose |
|---|---|---|---|
| `/` | GET | public | home page |
| `/register` | GET, POST | public | create a Regular User account |
| `/login` | GET, POST | public | log in (deactivated accounts are rejected) |
| `/logout` | GET | logged in / public | clear the current session |
| `/profile` | GET, POST | logged in | view/update username and password (role changes blocked) |
| `/dashboard` | GET | logged in | personal task summary statistics |
| `/tasks` | GET | logged in | list own tasks; query params `q`, `status`, `category_id`, `priority`, `sort_by` |
| `/tasks/new` | GET, POST | logged in | create a task (requires valid due date) |
| `/tasks/<id>` | GET | owner | task details |
| `/tasks/<id>/edit` | GET, POST | owner | edit a task (requires valid due date) |
| `/tasks/<id>/status` | POST | owner | update task status |
| `/tasks/<id>/due-date` | POST | owner | update task due date (requires valid due date) |
| `/tasks/<id>/delete` | POST | owner | delete a task |
| `/categories` | GET, POST | logged in | list / create own categories |
| `/categories/<id>/delete` | POST | owner | delete own category |
| `/admin/users` | GET | Administrator | list all users |
| `/admin/users/<id>/toggle-status` | POST | Administrator | activate / deactivate a regular user account |
| `/admin/logs` | GET | Administrator | view recent system activity logs |

## 6. Security and Access Control

- **Password hashing:** passwords are hashed with Werkzeug (`generate_password_hash` / `check_password_hash`) and never stored in plain text.
- **Role protection:** registration always assigns `Regular User`, and `profile_controller.py` rejects any `role` field submitted in profile update requests.
- **Authentication decorators:** `@login_required` verifies the active session user on every request; `@admin_required` additionally checks `user.is_administrator()`.
- **Task ownership:** `creator_id` always comes from the session. Read/write operations verify ownership via `task.belongs_to(user_id)` and SQL `WHERE creator_id = ?` filters.
- **SQL injection protection:** all queries use `?` placeholders. Dynamic sorting selects from a fixed `sort_map` dictionary rather than raw user input.
- **Admin safeguards:** administrators cannot deactivate their own account or any other Administrator account; every status toggle is recorded in `activity_logs`.
- **Configuration note:** `SECRET_KEY` in `config.py` and `debug=True` in `app.py` are set for local development and should be replaced via environment settings before production deployment.

## 7. Key Features Explained

### Search, filter, and sort (`TaskRepository.search_and_filter`)
- **Search:** `LIKE` on title and description.
- **Filter:** by status, category, and priority (`All` disables the filter).
- **Sort:** by due date (default, nulls last), creation date, priority (`High` first), or title.

### Dashboard statistics (`TaskRepository.get_task_statistics`)
Computes `total`, `pending`, `in_progress`, and `completed` task counts strictly scoped to the logged-in user's `creator_id`.

### Categories and priorities
- Users manage their own categories through `OrganizationController`; empty names are rejected.
- Priorities are constrained to `Low`, `Medium`, and `High`.

### Activity log
- `TaskRepository` writes `CREATE_TASK`, `UPDATE_TASK`, `UPDATE_STATUS`, `UPDATE_DUE_DATE`, and `DELETE_TASK` entries inside the same transaction as each task change.
- `admin_controller.py` logs `ACTIVATE_USER` and `DEACTIVATE_USER` via `ActivityLogRepository.log_action()`.
- Administrators view recent logs at `/admin/logs` ordered newest first.

## 8. Running the Project

### Locally (Windows)
```powershell
py -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python -m database.seed
python app.py
```
Open `http://127.0.0.1:5000`.

Demo accounts created by `python -m database.seed`:
- Administrator: `admin` / `AdminPassword123`
- Regular User: `ahmed_test` / `Password123`
- Regular User: `other_user` / `Password123`

### With Docker
```bash
docker build -t task-manager .
docker run -p 5000:5000 task-manager
```
Database tables are initialized automatically on container startup.

## 9. Testing

Run all 35 tests from the project root:
```bash
python -m unittest discover -s tests
```

| File | Tests | What it covers |
|---|---|---|
| `tests/test_tasks.py` | 8 | login protection, create/list, validation (including required due date), ownership |
| `tests/test_task_write.py` | 7 | edit, validation, status, due date, delete, activity logging, 403/404 handling |
| `tests/test_dashboard.py` | 6 | task statistics query, empty state, user isolation, login protection |
| `tests/test_organization_admin.py` | 10 | categories, keyword search, priority filter, admin user toggle, deactivated login, logging |
| `tests/test_auth_profile.py` | 4 | register/login/logout, profile updates, role-change blocking, `/admin/logs` access control |

Each test creates and removes a temporary SQLite database so local data is never modified.

## 10. Continuous Integration

`.github/workflows/ci.yml` runs on every push and pull request to `main` and `master`: it installs `requirements.txt`, executes `python -m unittest discover -s tests`, and builds the Docker image.

## 11. How to Extend the System

1. Update the schema in `database/schema.sql` (coordinate changes with the team).
2. Add or update the model class in `models/` if needed.
3. Put all SQL queries in the matching entity repository inside `repositories/`.
4. Add routes in a controller (register any new Blueprint in `app.py`) and protect them with `@login_required` or `@admin_required`.
5. Add or update templates in `views/templates/`.
6. Add unit tests in `tests/` using `create_app()` and `test_client()`.
