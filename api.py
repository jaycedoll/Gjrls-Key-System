import os
import re
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import database

app = FastAPI(title="Gjrls License API")

class VerifyRequest(BaseModel):
    key: str = Field(min_length=8, max_length=80)
    device_id: str = Field(min_length=8, max_length=128)

@app.on_event("startup")
def startup():
    database.init_db()

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/v1/verify")
def verify(payload: VerifyRequest):
    key = payload.key.strip().upper()
    device_id = payload.device_id.strip()
    if not re.fullmatch(r"[A-Z0-9_-]{8,128}", device_id):
        raise HTTPException(status_code=400, detail="Invalid device identifier.")
    ok, message = database.verify_and_bind(key, device_id)
    return {"authorized": ok, "message": message}
