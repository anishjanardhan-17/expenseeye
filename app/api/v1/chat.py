from fastapi import APIRouter
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional
from app.services.chatbot import answer_query

router = APIRouter()

class ChatRequest(BaseModel):
    message: str
    use_llm: Optional[bool] = True

@router.post("")
async def chat(req: ChatRequest):
    answer = await answer_query(req.message, use_llm=req.use_llm)
    return JSONResponse({"answer": answer})
