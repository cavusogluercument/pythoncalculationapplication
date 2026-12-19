"""Small, dependency-free persistent calculation history store."""

import json
from pathlib import Path

MAX_RECORDS = 5000


def default_history_path() -> Path:
    return Path.home() / ".python_calculation_suite" / "history.json"


def load_history(path: Path | None = None) -> list[tuple[str, str, str, str]]:
    target = path or default_history_path()
    try:
        payload = json.loads(target.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return []
    except (OSError, json.JSONDecodeError):
        return []
    if not isinstance(payload, list):
        return []
    records = []
    for item in payload[-MAX_RECORDS:]:
        if (isinstance(item, list) and len(item) == 4
                and all(isinstance(value, str) for value in item)):
            records.append(tuple(item))
    return records


def save_history(records: list[tuple[str, str, str, str]], path: Path | None = None) -> None:
    target = path or default_history_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_suffix(target.suffix + ".tmp")
    payload = [list(record) for record in records[-MAX_RECORDS:]]
    temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    temporary.replace(target)
