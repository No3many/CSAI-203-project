# Task Management System (CSAI 203)

Web application for organizing personal tasks, categories, priorities, deadlines, and basic task statistics, with administrator user management and system activity logs. Built with Python, Flask, and SQLite following the MVC + Repository architecture.

## Main Features

- **Authentication & Profile:** register, login, logout, and update username/password (users cannot change their own role).
- **Task Management:** create, view, edit, delete (with confirmation), update status (`Pending`, `In Progress`, `Completed`), and set required due dates.
- **Organization & Discovery:** custom per-user categories, priority levels (`Low`, `Medium`, `High`), keyword search, filtering, and sorting.
- **Dashboard:** personal summary showing total, pending, in-progress, and completed tasks.
- **Administration:** list all users, activate/deactivate regular accounts (admin accounts are protected), and review system activity logs.

## Local Setup (Windows)

```powershell
py -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python -m database.seed
python app.py
```

Open `http://127.0.0.1:5000`.

## Demo Accounts (inserted by `python -m database.seed`)

| Role | Username | Password |
|---|---|---|
| Administrator | `admin` | `AdminPassword123` |
| Regular User | `ahmed_test` | `Password123` |
| Regular User | `other_user` | `Password123` |

## Run with Docker

```bash
docker build -t task-manager .
docker run -p 5000:5000 task-manager
```

Database tables are created automatically on startup.

## Run Tests

```bash
python -m unittest discover -s tests
```

All tests run on a temporary SQLite database and do not modify local data.

## Continuous Integration

GitHub Actions (`.github/workflows/ci.yml`) runs on every push and pull request to `main`/`master` to install dependencies, execute the unit tests, and build the Docker image.

## Documentation

Developer architecture, database schema, and routes are documented in `docs/technical_documentation.md`.
