import re
import asyncio
from typing import Dict, Any, List, Optional
from datetime import datetime

ITEM_LINE_REGEX = re.compile(r"^(?P<name>[A-Za-z0-9 \-_/.,]+?)\s+(?P<qty>\d+(?:[.,]\d+)?)?\s*[xX\*]?\s*(?P<price>\d+[.,]\d{2})$")
TOTAL_REGEX = re.compile(r"\b(total|amount due|grand total)\b[\s:]*([\$₹€£]?\s*\d+[.,]\d{2})", re.I)
DATE_REGEX = re.compile(r"\b(\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{4}[/-]\d{1,2}[/-]\d{1,2})\b")
STORE_REGEX = re.compile(r"^(?:store|merchant|shop|supermarket|market|invoice|receipt)[:\s-]*([A-Za-z0-9 &'\.\-]+)$", re.I)
PRICE_LINE_REGEX = re.compile(r"([A-Za-z].*?)\s+(\d+[.,]\d{2})$")

async def parse_receipt(text: str) -> Dict[str, Any]:
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, _parse_sync, text)


def _parse_sync(text: str) -> Dict[str, Any]:
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    store_name = None
    date_str = None
    total_val: Optional[float] = None
    items: List[Dict[str, Any]] = []

    # Heuristics: first alphanumeric line as potential store if not a header word
    for i, line in enumerate(lines[:6]):
        if STORE_REGEX.search(line):
            store_name = STORE_REGEX.search(line).group(1).strip()
            break
        if not store_name and len(line) > 2 and not any(k in line.lower() for k in ["invoice", "receipt", "tax"]):
            store_name = line
            break

    for line in lines:
        d = DATE_REGEX.search(line)
        if d:
            date_str = d.group(0)
            try:
                # normalize to YYYY-MM-DD
                dt = _parse_any_date(date_str)
                date_str = dt.strftime("%Y-%m-%d")
            except Exception:
                pass
            break

    for line in lines:
        t = TOTAL_REGEX.search(line)
        if t:
            total_str = t.group(2)
            total_val = _to_float(total_str)
            break

    # items: look for lines ending with price
    for line in lines:
        m = PRICE_LINE_REGEX.search(line)
        if m:
            name = m.group(1).strip(" -:")
            price = _to_float(m.group(2))
            if name and price is not None:
                items.append({"name": name, "quantity": 1, "price": price})

    return {
        "store_name": store_name,
        "date": date_str,
        "total": total_val,
        "items": items,
    }


def _to_float(s: str) -> Optional[float]:
    if not s:
        return None
    s = s.replace(",", ".")
    s = re.sub(r"[^0-9.]", "", s)
    try:
        return float(s)
    except Exception:
        return None


def _parse_any_date(d: str) -> datetime:
    # try YYYY-MM-DD or DD/MM/YYYY etc
    for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%m/%d/%Y", "%Y/%m/%d", "%d-%m-%y", "%d/%m/%y", "%m/%d/%y"):
        try:
            return datetime.strptime(d, fmt)
        except Exception:
            continue
    # fallback: return today
    return datetime.today()
