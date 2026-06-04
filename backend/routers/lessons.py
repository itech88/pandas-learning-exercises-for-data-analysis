"""
routers/lessons.py
GET /api/lessons        — list all lessons (id, track, order, title)
GET /api/lessons/{id}   — full lesson detail
"""

from fastapi import APIRouter, HTTPException

from backend.content.lessons import LESSONS

router = APIRouter()

_by_id = {l["id"]: l for l in LESSONS}


@router.get("/lessons")
def list_lessons():
    return [
        {"id": l["id"], "track": l["track"], "order": l["order"], "title": l["title"]}
        for l in LESSONS
    ]


@router.get("/lessons/{lesson_id}")
def get_lesson(lesson_id: str):
    lesson = _by_id.get(lesson_id)
    if not lesson:
        raise HTTPException(status_code=404, detail=f"Lesson '{lesson_id}' not found.")
    return lesson
