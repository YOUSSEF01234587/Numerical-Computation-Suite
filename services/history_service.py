
import json
from pathlib import Path
from datetime import datetime


from services.storage_paths import HISTORY_FILE, DATA_DIR

DATA_DIR.mkdir(parents=True, exist_ok=True)


def ensure_history_file():
    HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)

    if not HISTORY_FILE.exists():
        HISTORY_FILE.write_text("[]", encoding="utf-8")


def load_history():
    ensure_history_file()

    try:
        with HISTORY_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)

        return data if isinstance(data, list) else []

    except (json.JSONDecodeError, OSError):
        return []


def save_history(method, inputs, result):
    history = load_history()

    record = {
        "id": len(history) + 1,
        "method": method,
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "inputs": inputs,
        "result": result
    }

    history.append(record)

    ensure_history_file()

    with HISTORY_FILE.open("w", encoding="utf-8") as file:
        json.dump(
            history,
            file,
            indent=4,
            ensure_ascii=False,
            default=str
        )

    return record


def clear_history():
    ensure_history_file()

    with HISTORY_FILE.open("w", encoding="utf-8") as file:
        json.dump([], file, indent=4)

    return True


def delete_history_item(record_id):
    history = load_history()

    updated = [
        item for item in history
        if item.get("id") != record_id
    ]

    with HISTORY_FILE.open("w", encoding="utf-8") as file:
        json.dump(
            updated,
            file,
            indent=4,
            ensure_ascii=False
        )

    return len(updated) != len(history)
