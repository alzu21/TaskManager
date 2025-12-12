# storage.py
from pathlib import Path
import json
from typing import List, Dict, Any
import uuid
from datetime import datetime

DATA_FILE = Path("tasks.json")

def _ensure_file():
    if not DATA_FILE.exists():
        DATA_FILE.write_text("[]")

def load_tasks() -> List[Dict[str, Any]]:
    _ensure_file()
    with DATA_FILE.open("r", encoding="utf-8") as f:
        try:
            data = json.load(f)
            return data
        except json.JSONDecodeError:
            return []

def save_tasks(tasks: List[Dict[str, Any]]) -> None:
    with DATA_FILE.open("w", encoding="utf-8") as f:
        json.dump(tasks, f, indent=2, default=str)

def add_task(title: str, description: str="", priority: str="Medium",
             tags: List[str]=None, due_date: str=None) -> Dict[str, Any]:
    if tags is None:
        tags = []
    tasks = load_tasks()
    task = {
        "id": str(uuid.uuid4()),
        "title": title,
        "description": description,
        "priority": priority,
        "tags": tags,
        "created_at": datetime.utcnow().isoformat(),
        "due_date": due_date,
        "completed": False,
        "completed_at": None
    }
    tasks.append(task)
    save_tasks(tasks)
    return task

def update_task(task_id: str, updates: Dict[str, Any]) -> bool:
    tasks = load_tasks()
    changed = False
    for t in tasks:
        if t["id"] == task_id:
            t.update(updates)
            changed = True
            # maintain completed_at timestamp
            if "completed" in updates and updates["completed"]:
                t["completed_at"] = datetime.utcnow().isoformat()
            if "completed" in updates and updates["completed"] is False:
                t["completed_at"] = None
            break
    if changed:
        save_tasks(tasks)
    return changed

def delete_task(task_id: str) -> bool:
    tasks = load_tasks()
    new_tasks = [t for t in tasks if t["id"] != task_id]
    if len(new_tasks) != len(tasks):
        save_tasks(new_tasks)
        return True
    return False
