from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Optional
import os
import uuid
from app.services.ocr import extract_text
from app.services.parser import parse_receipt
from app.services.storage import save_expense_record, get_expense_records, update_record

UPLOAD_DIR = "/workspace/app/data/uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

router = APIRouter()

class Item(BaseModel):
    name: str
    quantity: Optional[float] = 1
    price: float

class ReceiptParsed(BaseModel):
    store_name: Optional[str]
    date: Optional[str]
    total: Optional[float]
    items: List[Item] = []
    category: Optional[str] = None

@router.post("/upload")
async def upload_receipt(
    file: UploadFile = File(...),
    emotion: Optional[str] = Form(None),
    emotion_note: Optional[str] = Form(None),
    emotion_audio: Optional[UploadFile] = File(None),
):
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Please upload an image file.")

    uid = str(uuid.uuid4())
    dest_path = os.path.join(UPLOAD_DIR, f"{uid}_{file.filename}")
    with open(dest_path, "wb") as f:
        f.write(await file.read())

    audio_path = None
    if emotion_audio is not None:
        audio_dir = os.path.join(UPLOAD_DIR, "audio")
        os.makedirs(audio_dir, exist_ok=True)
        audio_path = os.path.join(audio_dir, f"{uid}_{emotion_audio.filename}")
        with open(audio_path, "wb") as af:
            af.write(await emotion_audio.read())

    text = await extract_text(dest_path)
    parsed = await parse_receipt(text)
    record = {
        **parsed,
        "source_path": dest_path,
        "emotion": emotion,
        "emotion_note": emotion_note,
        "emotion_audio_path": audio_path,
    }
    record_id = await save_expense_record(record)

    return JSONResponse({"id": record_id, "parsed": parsed})

@router.get("")
async def list_receipts():
    records = await get_expense_records(limit=100)
    return JSONResponse({"records": records})


class EmotionUpdate(BaseModel):
    emotion: Optional[str] = None
    emotion_note: Optional[str] = None


@router.post("/{record_id}/emotion")
async def update_emotion(record_id: str, payload: EmotionUpdate):
    await update_record(record_id, {"emotion": payload.emotion, "emotion_note": payload.emotion_note})
    return JSONResponse({"status": "updated"})
