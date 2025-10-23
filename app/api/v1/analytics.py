from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
from typing import Optional
from app.services.analytics import get_summary_stats, category_breakdown, monthly_trends
from app.services.forecast import forecast_next_month

router = APIRouter()

@router.get("/summary")
async def summary():
    return JSONResponse(await get_summary_stats())

@router.get("/categories")
async def categories():
    return JSONResponse(await category_breakdown())

@router.get("/trends")
async def trends():
    return JSONResponse(await monthly_trends())

@router.get("/forecast")
async def forecast(periods: Optional[int] = 30):
    try:
        result = await forecast_next_month(periods=periods)
        return JSONResponse(result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
