# ExpenseEye – Intelligent Receipt Reader & Expense Insight App

This is a minimal full-stack scaffold for ExpenseEye: upload receipts, OCR/NLP parsing, store to JSON DB, analytics endpoints, simple forecasting, and a chatbot.

## Backend (FastAPI)

- `POST /api/v1/receipts/upload`: Upload an image receipt; performs OCR + parsing, stores record.
- `GET /api/v1/receipts`: List stored receipts (last 100).
- `GET /api/v1/analytics/summary`: Total spend, number of receipts, average per receipt.
- `GET /api/v1/analytics/categories`: Category totals.
- `GET /api/v1/analytics/trends`: Monthly trends.
- `GET /api/v1/analytics/forecast`: Simple moving-average forecast.
- `POST /api/v1/chat`: Chatbot for expense questions (heuristics + optional OpenAI if `OPENAI_API_KEY`).

### Run backend

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Frontend (to be added)

React app with upload UI, dashboard charts, and chat interface.
