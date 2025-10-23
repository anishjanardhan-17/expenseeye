import os
import asyncio
from typing import Optional
from datetime import datetime
from .storage import _read_all

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

async def answer_query(message: str, use_llm: bool = True) -> str:
    # Simple heuristic answers for common queries; optionally call OpenAI if key present
    lower = message.lower()
    data = await _read_all()

    if "how much" in lower and "grocer" in lower and "last month" in lower:
        amt = _sum_by_category_and_month(data, "groceries", -1)
        return f"You spent approximately ${amt:.2f} on groceries last month."

    if "predict" in lower or "forecast" in lower:
        from .forecast import forecast_next_month
        f = await forecast_next_month()
        return f"Expected monthly spend: ${f.get('forecast_monthly', 0):.2f}."

    # Fallback: LLM if available
    if use_llm and OPENAI_API_KEY:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=OPENAI_API_KEY)
            prompt = (
                "You are an expense assistant. Answer briefly and helpfully about expenses.\n"
                f"User: {message}\nAssistant:"
            )
            resp = client.chat.completions.create(model="gpt-4o-mini", messages=[{"role": "user", "content": prompt}], max_tokens=120)
            return resp.choices[0].message.content
        except Exception:
            pass

    return "I can help with spend summaries, category totals, and forecasts. Try: 'How much did I spend on groceries last month?'"


def _sum_by_category_and_month(records, category: str, month_offset: int) -> float:
    from collections import defaultdict
    from dateutil.relativedelta import relativedelta

    totals = defaultdict(float)
    for r in records:
        cat = (r.get("category") or "").lower()
        d = r.get("date")
        if not d:
            continue
        try:
            dt = datetime.fromisoformat(d)
        except Exception:
            continue
        key = (dt.year, dt.month)
        if cat == category:
            amount = (r.get("total") or sum((i.get("price") or 0) for i in r.get("items", [])) or 0)
            totals[key] += amount

    today = datetime.today().replace(day=1)
    target = today + relativedelta(months=month_offset)
    key = (target.year, target.month)
    return round(totals.get(key, 0.0), 2)
