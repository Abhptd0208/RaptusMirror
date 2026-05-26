from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import requests
import os
from dotenv import load_dotenv

load_dotenv()

from ai.agent import BookRecommenderAgent

app = FastAPI(title="RaptusMirrorLibrary API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class RecommendRequest(BaseModel):
    description: str

class ScheduleRequest(BaseModel):
    book_title: str
    pages: int
    reading_style: str
    preferred_time: str

agent = BookRecommenderAgent()

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.post("/recommend")
async def recommend(req: RecommendRequest):
    if len(req.description.strip()) < 10:
        raise HTTPException(status_code=400, detail="Description too short")
    result = agent.run(req.description)
    return result

@app.post("/schedule")
async def schedule(req: ScheduleRequest):
    speed_map = {"fast": 40, "moderate": 25, "slow": 15}
    pages_per_day = speed_map.get(req.reading_style, 25)
    days_needed = round(req.pages / pages_per_day)

    schedule_data = {
        "book": req.book_title,
        "pages_per_day": pages_per_day,
        "duration_days": days_needed,
        "preferred_time": req.preferred_time
    }

    try:
        requests.post(
            "http://localhost:5678/webhook/reading-schedule",
            json=schedule_data,
            timeout=3
        )
    except Exception:
        pass

    return schedule_data