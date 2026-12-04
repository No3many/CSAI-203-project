# Task Management System — Phase 4 Starter

Starter project structure for the team's Flask + SQLite implementation.

## Architecture

- **Models:** represent application entities.
- **Views:** HTML templates and static assets.
- **Controllers:** Flask routes / request handling.
- **Repositories:** database operations, organized by entity (not by function).
- **Database:** connection helper, schema, and seed data.

Typical flow: View → Controller → Repository → Database.

## Important team rules

1. Keep one repository per entity/table. Do not create a new repository for every function.
2. Coordinate changes to shared files (`app.py`, `config.py`, `database/`, and shared repositories) before editing.
3. Each member works on their own Git branch and opens a pull request to `master`.
4. Confirm every table, field, and requirement against the approved SRS/SDD before implementing it. This scaffold intentionally does not invent the database schema.

## Setup (Windows)

```powershell
py -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Then open the local address printed in the terminal.
