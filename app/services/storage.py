import os
import json
import asyncio
from typing import Dict, Any, List, Optional
from datetime import datetime

DATA_DIR = "/workspace/app/db"
DB_FILE = os.path.join(DATA_DIR, "expenses.json")
os.makedirs(DATA_DIR, exist_ok=True)

async def _read_all() -> List[Dict[str, Any]]:
    if not os.path.exists(DB_FILE):
        return []
    loop = asyncio.get_event_loop()
    def _read():
        with open(DB_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return await loop.run_in_executor(None, _read)

async def _write_all(records: List[Dict[str, Any]]) -> None:
    loop = asyncio.get_event_loop()
    def _write():
        with open(DB_FILE, "w", encoding="utf-8") as f:
            json.dump(records, f, ensure_ascii=False, indent=2)
    await loop.run_in_executor(None, _write)

async def save_expense_record(record: Dict[str, Any]) -> str:
    records = await _read_all()
    record = dict(record)
    record_id = record.get("id") or f"rec_{len(records)+1}_{int(datetime.now().timestamp())}"
    record["id"] = record_id

    # derive category naive
    if not record.get("category"):
        record["category"] = _derive_category(record)

    records.append(record)
    await _write_all(records)
    return record_id

async def get_expense_records(limit: Optional[int] = None) -> List[Dict[str, Any]]:
    records = await _read_all()
    if limit:
        return records[-limit:]
    return records


def _derive_category(record: Dict[str, Any]) -> str:
    name = (record.get("store_name") or "").lower()
    if any(k in name for k in ["market", "grocery", "mart", "store"]):
        return "groceries"
    if any(k in name for k in ["fuel", "gas", "petrol"]):
        return "transport"
    if any(k in name for k in ["pharma", "medical", "health"]):
        return "health"
    return "other"


async def update_record(record_id: str, updates: Dict[str, Any]) -> None:
    records = await _read_all()
    changed = False
    for r in records:
        if r.get("id") == record_id:
            for k, v in updates.items():
                if v is not None:
                    r[k] = v
            changed = True
            break
    if changed:
        await _write_all(records)
