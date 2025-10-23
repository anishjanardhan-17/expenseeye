import asyncio
from typing import Dict, Any
import pandas as pd
from datetime import datetime
from .analytics import monthly_trends

async def forecast_next_month(periods: int = 30) -> Dict[str, Any]:
    # Simple baseline using moving average over months (avoid heavy Prophet for demo)
    trends = await monthly_trends()
    months = trends.get("months", [])
    amounts = trends.get("amounts", [])
    if not months or not amounts:
        return {"forecast": 0.0}

    window = min(3, len(amounts))
    avg = sum(amounts[-window:]) / window
    # Pretend to distribute average monthly spend into daily expected spend
    daily = round(avg / 30.0, 2)
    return {"forecast_monthly": round(avg, 2), "forecast_daily": daily}
