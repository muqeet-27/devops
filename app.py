import atexit
import logging
import os
import sqlite3
import sys
from pathlib import Path

from flask import Flask, current_app, g, jsonify, redirect, render_template, request, url_for


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_mapping(
        DATABASE=os.environ.get(
            "STUDENT_DATABASE",
            str(Path(app.instance_path) / "students.db"),
        ),
    )

    if test_config:
        app.config.update(test_config)

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        stream=sys.__stderr__,
    )
    app.logger.info("Student Management System application started")

    def get_db():
        if "db" not in g:
            database_path = Path(current_app.config["DATABASE"])
            database_path.parent.mkdir(parents=True, exist_ok=True)
            g.db = sqlite3.connect(database_path)
            g.db.row_factory = sqlite3.Row
        return g.db

    @app.teardown_appcontext
    def close_db(_error=None):
        database = g.pop("db", None)
        if database is not None:
            database.close()

    def init_db():
        get_db().execute(
            """
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                usn TEXT NOT NULL,
                course TEXT NOT NULL
            )
            """
        )
        get_db().commit()

    @app.before_request
    def ensure_database():
        init_db()

    @app.errorhandler(500)
    def handle_internal_error(error):
        app.logger.exception("Unhandled application error: %s", error)
        return render_template("error.html"), 500

    @app.get("/")
    def index():
        students = get_db().execute(
            "SELECT id, name, usn, course FROM students ORDER BY id DESC"
        ).fetchall()
        return render_template("index.html", students=students)

    @app.post("/students")
    def add_student():
        name = request.form.get("name", "").strip()
        usn = request.form.get("usn", "").strip()
        course = request.form.get("course", "").strip()
        if not all((name, usn, course)):
            return render_template(
                "index.html",
                students=get_db().execute(
                    "SELECT id, name, usn, course FROM students ORDER BY id DESC"
                ).fetchall(),
                error="Please fill in the name, USN, and course.",
                form_data={"name": name, "usn": usn, "course": course},
            ), 400

        database = get_db()
        database.execute(
            "INSERT INTO students (name, usn, course) VALUES (?, ?, ?)",
            (name, usn, course),
        )
        database.commit()
        app.logger.info("Added student with USN %s", usn)
        return redirect(url_for("index"))

    @app.post("/students/<int:student_id>/delete")
    def delete_student(student_id):
        database = get_db()
        cursor = database.execute("DELETE FROM students WHERE id = ?", (student_id,))
        database.commit()
        if cursor.rowcount:
            app.logger.info("Deleted student record %s", student_id)
        return redirect(url_for("index"))

    @app.get("/health")
    def health():
        try:
            get_db().execute("SELECT 1").fetchone()
        except sqlite3.Error:
            app.logger.exception("Health check failed: database is unavailable")
            return jsonify(status="unhealthy"), 503
        return jsonify(status="ok"), 200

    return app


app = create_app()


@atexit.register
def log_shutdown():
    app.logger.info("Student Management System application shutting down")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")))
