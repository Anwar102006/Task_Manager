# CLI Task Manager

This is the terminal (CLI) interface for the Task Manager.

What it is
- A simple interactive command-line application to add, view, update, delete, search, filter, and export tasks.
- Uses a shared `tasks.json` file in the project root to store data.

Requirements
- Python 3.8+
- Dependencies: see `cli/requirements.txt` (contains `tabulate`).

Install
From the project root run:

```bash
python -m pip install -r cli/requirements.txt
```

Run
Run from the project root so the CLI and GUI share `tasks.json`:

```bash
python cli/task_manager.py
```

Notes
- The CLI uses `tabulate` for pretty tables.
- Exports are written to `tasks_export.csv` in the current working directory.
- If `tasks.json` does not exist, the app will start with an empty task list and create it when saving.
