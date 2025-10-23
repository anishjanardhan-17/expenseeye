import asyncio
from typing import Dict, Any
from collections import defaultdict
from datetime import datetime
from .storage import _read_all

async def get_summary_stats() -> Dict[str, Any]:
    data = await _read_all()
    total_spend = sum((r.get("total") or sum((i.get("price") or 0) for i in r.get("items", [])) or 0) for r in data)
    num_receipts = len(data)
    avg_per_receipt = total_spend / num_receipts if num_receipts else 0
    return {
        "total_spend": round(total_spend, 2),
        "num_receipts": num_receipts,
        "avg_per_receipt": round(avg_per_receipt, 2),
    }

async def category_breakdown() -> Dict[str, Any]:
    data = await _read_all()
    totals = defaultdict(float)
    for r in data:
        cat = r.get("category") or "other"
        amount = (r.get("total") or sum((i.get("price") or 0) for i in r.get("items", [])) or 0)
        totals[cat] += amount
    return {"categories": {k: round(v, 2) for k, v in totals.items()}}

async def monthly_trends() -> Dict[str, Any]:
    data = await _read_all()
    monthly = defaultdict(float)
    for r in data:
        d = r.get("date")
        if not d:
            continue
        try:
            dt = datetime.fromisoformat(d)
        except Exception:
            continue
        key = dt.strftime("%Y-%m")
        amount = (r.get("total") or sum((i.get("price") or 0) for i in r.get("items", [])) or 0)
        monthly[key] += amount
    # sort by month key
    sorted_items = sorted(monthly.items())
    return {"months": [k for k, _ in sorted_items], "amounts": [round(v, 2) for _, v in sorted_items]}
