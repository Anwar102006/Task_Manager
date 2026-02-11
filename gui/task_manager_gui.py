"""
Simple GUI Task Manager using Tkinter

Run:
    python task_manager_gui.py

This uses the existing `tasks.json` file in the same folder.
"""
import json
import os
import csv
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox

TASKS_FILE = 'tasks.json'
DATE_FORMAT = '%Y-%m-%d'
PRIORITY_LEVELS = ['Low', 'Medium', 'High']


def load_tasks():
    if not os.path.exists(TASKS_FILE):
        return []
    with open(TASKS_FILE, 'r', encoding='utf-8') as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []


def save_tasks(tasks):
    with open(TASKS_FILE, 'w', encoding='utf-8') as f:
        json.dump(tasks, f, indent=4)


def generate_task_id(tasks):
    existing_ids = {task['id'] for task in tasks}
    new_id = 1
    while str(new_id) in existing_ids:
        new_id += 1
    return str(new_id)


def validate_date(date_str):
    try:
        datetime.strptime(date_str, DATE_FORMAT)
        return True
    except Exception:
        return False


class TaskManagerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title('Task Manager')
        self.tasks = load_tasks()
        self.create_widgets()
        self.refresh_tree()

    def create_widgets(self):
        frm = ttk.Frame(self.root, padding=10)
        frm.pack(fill='both', expand=True)

        cols = ('ID', 'Title', 'Due Date', 'Status', 'Priority')
        self.tree = ttk.Treeview(frm, columns=cols, show='headings', selectmode='browse')
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=100, anchor='w')
        self.tree.column('Title', width=250)
        self.tree.pack(fill='both', expand=True, side='top')

        btn_frm = ttk.Frame(frm)
        btn_frm.pack(fill='x', pady=8)

        ttk.Button(btn_frm, text='Add', command=self.add_task).pack(side='left', padx=4)
        ttk.Button(btn_frm, text='Edit', command=self.edit_task).pack(side='left', padx=4)
        ttk.Button(btn_frm, text='Delete', command=self.delete_task).pack(side='left', padx=4)
        ttk.Button(btn_frm, text='Mark Completed', command=self.mark_completed).pack(side='left', padx=4)
        ttk.Button(btn_frm, text='Export CSV', command=self.export_csv).pack(side='left', padx=4)
        ttk.Button(btn_frm, text='Refresh', command=self.refresh_tree).pack(side='right', padx=4)
        ttk.Button(btn_frm, text='Exit', command=self.root.quit).pack(side='right', padx=4)

    def refresh_tree(self):
        self.tasks = load_tasks()
        for i in self.tree.get_children():
            self.tree.delete(i)
        for t in self.tasks:
            self.tree.insert('', 'end', values=(t['id'], t['title'], t['due_date'], t['status'], t.get('priority', 'Medium')))

    def add_task(self):
        TaskEditDialog(self.root, on_save=self._add_task_save)

    def _add_task_save(self, data):
        tasks = load_tasks()
        task_id = generate_task_id(tasks)
        task = {
            'id': task_id,
            'title': data['title'],
            'description': data['description'],
            'due_date': data['due_date'],
            'status': 'Pending',
            'priority': data['priority']
        }
        tasks.append(task)
        save_tasks(tasks)
        self.refresh_tree()

    def edit_task(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo('Edit Task', 'Please select a task to edit.')
            return
        item = self.tree.item(sel[0])
        task_id = item['values'][0]
        for t in self.tasks:
            if t['id'] == str(task_id):
                TaskEditDialog(self.root, task=t, on_save=lambda d: self._edit_task_save(t['id'], d))
                return

    def _edit_task_save(self, task_id, data):
        tasks = load_tasks()
        for t in tasks:
            if t['id'] == str(task_id):
                t['title'] = data['title']
                t['description'] = data['description']
                t['due_date'] = data['due_date']
                t['priority'] = data['priority']
                break
        save_tasks(tasks)
        self.refresh_tree()

    def delete_task(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo('Delete Task', 'Please select a task to delete.')
            return
        if not messagebox.askyesno('Confirm', 'Delete selected task?'):
            return
        item = self.tree.item(sel[0])
        task_id = str(item['values'][0])
        tasks = load_tasks()
        tasks = [t for t in tasks if t['id'] != task_id]
        save_tasks(tasks)
        self.refresh_tree()

    def mark_completed(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo('Mark Completed', 'Please select a task.')
            return
        item = self.tree.item(sel[0])
        task_id = str(item['values'][0])
        tasks = load_tasks()
        for t in tasks:
            if t['id'] == task_id:
                t['status'] = 'Completed'
                break
        save_tasks(tasks)
        self.refresh_tree()

    def export_csv(self):
        filename = 'tasks_export.csv'
        tasks = load_tasks()
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['ID', 'Title', 'Description', 'Due Date', 'Status', 'Priority'])
            for t in tasks:
                writer.writerow([t['id'], t['title'], t.get('description',''), t['due_date'], t['status'], t.get('priority','Medium')])
        messagebox.showinfo('Export', f'Exported to {filename}')


class TaskEditDialog:
    def __init__(self, parent, task=None, on_save=None):
        self.task = task
        self.on_save = on_save
        self.top = tk.Toplevel(parent)
        self.top.transient(parent)
        self.top.grab_set()
        self.top.title('Edit Task' if task else 'Add Task')
        self.build()
        if task:
            self.populate()

    def build(self):
        frm = ttk.Frame(self.top, padding=10)
        frm.pack(fill='both', expand=True)

        ttk.Label(frm, text='Title:').grid(row=0, column=0, sticky='w')
        self.title_var = tk.StringVar()
        ttk.Entry(frm, textvariable=self.title_var, width=50).grid(row=0, column=1, sticky='w')

        ttk.Label(frm, text='Description:').grid(row=1, column=0, sticky='nw')
        self.desc_txt = tk.Text(frm, width=50, height=6)
        self.desc_txt.grid(row=1, column=1, sticky='w')

        ttk.Label(frm, text='Due Date (YYYY-MM-DD):').grid(row=2, column=0, sticky='w')
        self.due_var = tk.StringVar()
        ttk.Entry(frm, textvariable=self.due_var).grid(row=2, column=1, sticky='w')

        ttk.Label(frm, text='Priority:').grid(row=3, column=0, sticky='w')
        self.prio_var = tk.StringVar(value='Medium')
        ttk.OptionMenu(frm, self.prio_var, 'Medium', *PRIORITY_LEVELS).grid(row=3, column=1, sticky='w')

        btn_frm = ttk.Frame(frm)
        btn_frm.grid(row=4, column=0, columnspan=2, pady=8)
        ttk.Button(btn_frm, text='Save', command=self.save).pack(side='left', padx=4)
        ttk.Button(btn_frm, text='Cancel', command=self.top.destroy).pack(side='left', padx=4)

    def populate(self):
        self.title_var.set(self.task.get('title',''))
        self.desc_txt.delete('1.0', 'end')
        self.desc_txt.insert('1.0', self.task.get('description',''))
        self.due_var.set(self.task.get('due_date',''))
        self.prio_var.set(self.task.get('priority','Medium'))

    def save(self):
        title = self.title_var.get().strip()
        desc = self.desc_txt.get('1.0', 'end').strip()
        due = self.due_var.get().strip()
        pr = self.prio_var.get()
        if not title:
            messagebox.showerror('Validation', 'Title required')
            return
        if not validate_date(due):
            messagebox.showerror('Validation', f'Due date must be {DATE_FORMAT}')
            return
        if pr not in PRIORITY_LEVELS:
            messagebox.showerror('Validation', 'Invalid priority')
            return
        if self.on_save:
            self.on_save({'title': title, 'description': desc, 'due_date': due, 'priority': pr})
        self.top.destroy()


if __name__ == '__main__':
    root = tk.Tk()
    app = TaskManagerGUI(root)
    root.mainloop()
