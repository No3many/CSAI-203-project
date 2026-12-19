# Technical Documentation — Task Management System (CSAI 203)

This document is for developers. It explains how the project is organized, how the database is designed, how the main parts talk to each other, and how to run, test, and extend the system.

## 1. Technology Stack

| Part | Technology |
|---|---|
| Language | Python 3.11 |
| Web framework | Flask 3 (Blueprints + Jinja2 templates) |
| Database | SQLite (file: `database/task_management.db`) |
| Password security | Werkzeug (`generate_password_hash` / `check_password_hash`) |
| Tests | `unittest` + Flask `test_client()` |
| Container | Docker (`python:3.11-slim`) |
| CI | GitHub Actions (`.github/workflows/ci.yml`) |

## 2. Architecture

The project follows **MVC** with a **Repository** layer:

```
Browser  →  Controller (Flask route)  →  Repository (SQL)  →  SQLite
                 ↓
              View (Jinja2 template)
```

- **Models** (`models/`): plain Python classes that represent data (`User`, `Task`, `ActivityLog`).
- **Views** (`views/templates/`, `views/static/`): HTML pages and CSS.
- **Controllers** (`controllers/`): receive requests, validate input, check login/role/ownership, and choose the page to return.
- **Repositories** (`repositories/`): the only place where SQL is written. One repository per entity.
- **Database** (`database/`): connection helper, schema, and seed data.

Rule: controllers and templates never contain SQL. All database access goes through a repository.

## 3. Project Structure

```
CSAI-203-Project/
├── app.py                      Application factory: create_app()
├── config.py                   SECRET_KEY and database path
├── requirements.txt
├── Dockerfile
├── .github/workflows/ci.yml    GitHub Actions workflow
├── controllers/
│   ├── auth_controller.py          register, login, logout, login_required, admin_required
│   ├── task_controller.py          task list (search/filter/sort), create, details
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
│   ├── templates/              home.html, auth/, tasks/, categories/, admin/
│   └── static/css/style.css
├── tests/                      test_tasks.py, test_task_write.py, test_organization_admin.py
└── docs/                       documentation
```

## 4. Database Design

SQLite with `PRAGMA foreign_keys = ON` (set in `database/db.py` for every connection). The schema is in `database/schema.sql`.

### `users`
| Column | Type | Notes |
|---|---|---|
| id | INTEGER PK | auto increment |
| username | TEXT | unique, 3–30 characters, letters/digits/underscore only |
| password_hash | TEXT | never the plain password |
| role | TEXT | `'Regular User'` (default) or `'Administrator'` |
| is_active | INTEGER | 1 = active, 0 = deactivated |
| created_at | DATETIME | default current time |

### `categories`
`id`, `user_id` (FK → users, `ON DELETE CASCADE`), `name`, `description`. Categories belong to one user.

### `tasks`
`id`, `creator_id` (FK → users, CASCADE), `assignee_id` (FK → users, SET NULL), `category_id` (FK → categories, **SET NULL**), `title`, `description`, `status` (`Pending` / `In Progress` / `Completed`), `due_date`, `priority` (`Low` / `Medium` / `High`), `created_at`.

### `activity_logs`
`id`, `user_id` (FK → users, CASCADE), `action`, `details`, `timestamp`.

### Relationships
- One user has many tasks, categories, and activity logs.
- One category groups many tasks. Deleting a category keeps its tasks (their `category_id` becomes NULL).
- Deleting a user deletes their tasks, categories, and logs.

> **Known difference from the Design Document:** the Design Document describes a separate `priorities` table with `tasks.priority_id`. The implemented code stores the priority directly in `tasks.priority` (restricted by a `CHECK` constraint), and the allowed levels (Low, Medium, High) are defined in `repositories/priority_repository.py`. The team should decide whether to update the code or the document so they match.

## 5. Routes

| URL | Method | Access | Purpose |
|---|---|---|---|
| `/` | GET | public | home page |
| `/register` | GET, POST | public | create a Regular User account |
| `/login` | GET, POST | public | log in (deactivated accounts are rejected) |
| `/logout` | GET | logged in | end the session |
| `/tasks` | GET | logged in | list own tasks; query params `q`, `status`, `category_id`, `priority`, `sort_by` |
| `/tasks/new` | GET, POST | logged in | create a task |
| `/tasks/<id>` | GET | owner | task details |
| `/tasks/<id>/edit` | GET, POST | owner | edit a task |
| `/tasks/<id>/status` | POST | owner | update status |
| `/tasks/<id>/due-date` | POST | owner | update due date |
| `/tasks/<id>/delete` | POST | owner | delete a task |
| `/categories` | GET, POST | logged in | list / create own categories |
| `/categories/<id>/delete` | POST | owner | delete own category |
| `/admin/users` | GET | Administrator | list all users |
| `/admin/users/<id>/toggle-status` | POST | Administrator | activate / deactivate a user |
| `/admin/logs` | GET | Administrator | view recent activity logs |

## 6. Security and Access Control

- **Passwords** are hashed with Werkzeug and never stored in plain text.
- **Registration** always creates a `Regular User`. Users cannot choose or change their own role.
- **`@login_required`** checks the session on every request and rejects missing or deactivated users.
- **`@admin_required`** does the same and also requires the `Administrator` role.
- **Task ownership**: the task owner comes from the session (never from a form field), and task repositories filter by `creator_id`, so one user cannot open or change another user's tasks.
- **SQL injection**: all queries use `?` placeholders. The search/filter query adds conditions dynamically but always passes the values as parameters. The sort column is chosen from a fixed dictionary, not from raw user input.
- **User management rules** (`admin_controller.py`): an administrator cannot deactivate their own account or any other Administrator account, and every status change is written to the activity log.

## 7. Key Features Explained

### Search, filter, and sort (`TaskRepository.search_and_filter`)
- **Search**: `LIKE` on title and description.
- **Filter**: by status, category, and priority (`All` means no filter).
- **Sort**: by due date (default, tasks without a date last), creation date, priority (High first), or title.

### Categories and priorities
- Categories are created and deleted by their owner (`OrganizationController`). An empty name is rejected.
- Priorities are fixed: Low, Medium, High (`PriorityRepository`).

### Activity log
`ActivityLogRepository.log_action(user_id, action, details)` stores who did what and when. Task create/edit/delete/status/due-date changes are logged by the task repository, and user activation/deactivation is logged by the admin controller. Administrators read the log at `/admin/logs`.

## 8. Running the Project

### Locally
```bash
python -m venv venv
venv\Scripts\activate          # Windows  (Linux/Mac: source venv/bin/activate)
pip install -r requirements.txt
python -m database.seed        # creates the database tables and sample data (run once, from the project root)
python app.py
```
Open `http://127.0.0.1:5000`.

### With Docker
```bash
docker build -t task-manager .
docker run -p 5000:5000 task-manager
```

## 9. Testing

Run all tests from the project root:
```bash
python -m unittest discover -s tests
```

| File | What it covers |
|---|---|
| `tests/test_tasks.py` | login protection, create/list, validation, ownership |
| `tests/test_task_write.py` | edit, status, due date, delete, activity log, ownership |
| `tests/test_organization_admin.py` | categories, search/filter by keyword and priority, admin user management, deactivated login, logging |

Each test creates a temporary SQLite database, so tests never touch the real data.

## 10. Continuous Integration

`.github/workflows/ci.yml` runs on every push and pull request to `main`/`master`: it installs the requirements, runs the unit tests, and builds the Docker image. A failing test shows up on the pull request before merging.

## 11. How to Extend the System

1. Add or change the table in `database/schema.sql` (coordinate with the team, this file is shared).
2. Add a model class in `models/` if the data needs one.
3. Put every SQL query in a repository in `repositories/`.
4. Add the route in a controller (new controllers must be registered as a Blueprint in `app.py`). Protect it with `@login_required` or `@admin_required`.
5. Add the template in `views/templates/`.
6. Write tests in `tests/` using `create_app()` and `test_client()`.
