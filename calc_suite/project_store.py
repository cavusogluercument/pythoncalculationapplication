"""SQLite-backed engineering project and calculation archive."""

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

SCHEMA_VERSION = 1


def default_database_path() -> Path:
    return Path.home() / ".python_calculation_suite" / "projects.sqlite3"


class ProjectStore:
    """Persistent project metadata and JSON calculation snapshots."""

    def __init__(self, database_path=None):
        self.database_path = Path(database_path or default_database_path())
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self):
        connection = sqlite3.connect(self.database_path, timeout=10)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def _initialize(self):
        with self._connect() as connection:
            connection.execute("PRAGMA journal_mode = WAL")
            connection.executescript("""
                CREATE TABLE IF NOT EXISTS projects (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    description TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    archived INTEGER NOT NULL DEFAULT 0 CHECK(archived IN (0, 1))
                );
                CREATE INDEX IF NOT EXISTS idx_projects_updated
                    ON projects(archived, updated_at DESC);
                CREATE TABLE IF NOT EXISTS calculations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    project_id INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
                    title TEXT NOT NULL,
                    module TEXT NOT NULL,
                    parameters_json TEXT NOT NULL,
                    results_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_calculations_project
                    ON calculations(project_id, created_at DESC);
                CREATE TABLE IF NOT EXISTS metadata (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                );
            """)
            connection.execute(
                "INSERT OR IGNORE INTO metadata(key, value) VALUES('schema_version', ?)",
                (str(SCHEMA_VERSION),),
            )

    @staticmethod
    def _now():
        return datetime.now(timezone.utc).isoformat(timespec="seconds")

    def create_project(self, name, description=""):
        name = str(name).strip()
        if not name or len(name) > 120:
            raise ValueError("Project name must contain 1 to 120 characters.")
        if len(str(description)) > 2000:
            raise ValueError("Project description must not exceed 2,000 characters.")
        now = self._now()
        with self._connect() as connection:
            cursor = connection.execute(
                "INSERT INTO projects(name, description, created_at, updated_at) VALUES(?,?,?,?)",
                (name, str(description).strip(), now, now),
            )
            return cursor.lastrowid

    def list_projects(self, include_archived=False):
        query = "SELECT p.*, COUNT(c.id) AS calculation_count FROM projects p " \
                "LEFT JOIN calculations c ON c.project_id=p.id "
        if not include_archived:
            query += "WHERE p.archived=0 "
        query += "GROUP BY p.id ORDER BY p.updated_at DESC, p.id DESC"
        with self._connect() as connection:
            return [dict(row) for row in connection.execute(query)]

    def get_project(self, project_id):
        with self._connect() as connection:
            row = connection.execute("SELECT * FROM projects WHERE id=?", (int(project_id),)).fetchone()
            return dict(row) if row else None

    def update_project(self, project_id, *, name=None, description=None):
        project = self.get_project(project_id)
        if project is None:
            raise KeyError(f"Project {project_id} does not exist.")
        new_name = project["name"] if name is None else str(name).strip()
        new_description = project["description"] if description is None else str(description).strip()
        if not new_name or len(new_name) > 120:
            raise ValueError("Project name must contain 1 to 120 characters.")
        if len(new_description) > 2000:
            raise ValueError("Project description must not exceed 2,000 characters.")
        with self._connect() as connection:
            connection.execute(
                "UPDATE projects SET name=?, description=?, updated_at=? WHERE id=?",
                (new_name, new_description, self._now(), int(project_id)),
            )

    def archive_project(self, project_id, archived=True):
        with self._connect() as connection:
            cursor = connection.execute(
                "UPDATE projects SET archived=?, updated_at=? WHERE id=?",
                (int(bool(archived)), self._now(), int(project_id)),
            )
            if not cursor.rowcount:
                raise KeyError(f"Project {project_id} does not exist.")

    def delete_project(self, project_id):
        with self._connect() as connection:
            cursor = connection.execute("DELETE FROM projects WHERE id=?", (int(project_id),))
            if not cursor.rowcount:
                raise KeyError(f"Project {project_id} does not exist.")

    def add_calculation(self, project_id, title, module, parameters, results):
        title, module = str(title).strip(), str(module).strip()
        if not title or not module:
            raise ValueError("Calculation title and module are required.")
        parameters_json = json.dumps(parameters, ensure_ascii=False, allow_nan=False)
        results_json = json.dumps(results, ensure_ascii=False, allow_nan=False)
        now = self._now()
        with self._connect() as connection:
            cursor = connection.execute(
                "INSERT INTO calculations(project_id,title,module,parameters_json,results_json,created_at) "
                "VALUES(?,?,?,?,?,?)",
                (int(project_id), title, module, parameters_json, results_json, now),
            )
            connection.execute("UPDATE projects SET updated_at=? WHERE id=?",
                               (now, int(project_id)))
            return cursor.lastrowid

    def list_calculations(self, project_id):
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT * FROM calculations WHERE project_id=? ORDER BY created_at DESC, id DESC",
                (int(project_id),),
            ).fetchall()
        records = []
        for row in rows:
            item = dict(row)
            item["parameters"] = json.loads(item.pop("parameters_json"))
            item["results"] = json.loads(item.pop("results_json"))
            records.append(item)
        return records


    def export_project(self, project_id, output_path):
        """Export project metadata and calculation snapshots as portable JSON."""
        project = self.get_project(project_id)
        if project is None:
            raise KeyError(f"Project {project_id} does not exist.")
        payload = {
            "format": "python-calculation-suite-project",
            "schema_version": SCHEMA_VERSION,
            "project": project,
            "calculations": self.list_calculations(project_id),
        }
        target = Path(output_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        temporary = target.with_suffix(target.suffix + ".tmp")
        temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=2, allow_nan=False),
                             encoding="utf-8")
        temporary.replace(target)
        return target

    def import_project(self, input_path):
        """Import a portable project JSON document as a new project."""
        source = Path(input_path)
        payload = json.loads(source.read_text(encoding="utf-8"))
        if not isinstance(payload, dict) or payload.get("format") != "python-calculation-suite-project":
            raise ValueError("This file is not a supported Calculation Suite project export.")
        project = payload.get("project")
        calculations = payload.get("calculations")
        if not isinstance(project, dict) or not isinstance(calculations, list):
            raise ValueError("Project export is missing required data.")
        project_id = self.create_project(project.get("name", ""), project.get("description", ""))
        try:
            for item in calculations:
                if not isinstance(item, dict):
                    raise ValueError("Invalid calculation entry in project export.")
                self.add_calculation(
                    project_id, item.get("title", ""), item.get("module", ""),
                    item.get("parameters", {}), item.get("results", {}),
                )
        except (TypeError, ValueError, KeyError):
            self.delete_project(project_id)
            raise
        return project_id
