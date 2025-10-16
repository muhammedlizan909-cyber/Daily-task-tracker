from flask import Flask, render_template, request, redirect, url_for
import sqlite3
import os

app = Flask(__name__)

# -----------------------------
# Database setup
# -----------------------------
DB_NAME = "tasks.db"


def init_db():
    """Create the tasks table if it doesn't exist."""
    if not os.path.exists(DB_NAME):
        with sqlite3.connect(DB_NAME) as conn:
            conn.execute('''
                CREATE TABLE tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    completed BOOLEAN NOT NULL DEFAULT 0
                )
            ''')
        print("Database initialized successfully.")


init_db()

# -----------------------------
# Routes
# -----------------------------


@app.route('/')
def index():
    """Display all tasks."""
    with sqlite3.connect(DB_NAME) as conn:
        tasks = conn.execute("SELECT * FROM tasks").fetchall()
    return render_template("index.html", tasks=tasks)


@app.route('/add', methods=['POST'])
def add_task():
    """Add a new task."""
    title = request.form.get('title')
    if title.strip():
        with sqlite3.connect(DB_NAME) as conn:
            conn.execute("INSERT INTO tasks (title) VALUES (?)", (title,))
    return redirect(url_for('index'))


@app.route('/complete/<int:task_id>')
def complete_task(task_id):
    """Mark a task as completed (toggle)."""
    with sqlite3.connect(DB_NAME) as conn:
        current = conn.execute(
            "SELECT completed FROM tasks WHERE id = ?", (task_id,)).fetchone()
        if current:
            new_status = 0 if current[0] else 1
            conn.execute(
                "UPDATE tasks SET completed = ? WHERE id = ?", (new_status, task_id))
    return redirect(url_for('index'))


@app.route('/delete/<int:task_id>')
def delete_task(task_id):
    """Delete a task."""
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    return redirect(url_for('index'))


# -----------------------------
# Run the app
# -----------------------------
if __name__ == "__main__":
    app.run(debug=True)
