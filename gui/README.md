# GUI Task Manager

This is the graphical (Tkinter) interface for the Task Manager.

What it is
- A Tkinter-based GUI to view, add, edit, delete, mark complete, and export tasks.
- Uses the shared `tasks.json` file in the project root for data.

Requirements
- Python 3.8+ (Tkinter typically included with standard Python installations)

Run
Run from the project root so the GUI and CLI share `tasks.json`:

```bash
python gui/task_manager_gui.py
```

Notes
- No additional pip packages are required for the GUI (Tkinter is part of the standard library on most Python builds).
- Exports are written to `tasks_export.csv` in the current working directory.
- If `tasks.json` does not exist, the GUI will start with an empty task list and create it when saving.
