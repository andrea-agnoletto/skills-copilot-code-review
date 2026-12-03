"""Public and teacher-managed announcement endpoints."""

from datetime import date
from typing import Optional

from bson import ObjectId
from bson.errors import InvalidId
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

from ..authentication import get_authenticated_teacher
from ..database import announcements_collection

router = APIRouter(prefix="/announcements", tags=["announcements"])


class AnnouncementInput(BaseModel):
    """Announcement content and its optional start and required expiry dates."""

    message: str = Field(min_length=1, max_length=500)
    start_date: Optional[date] = None
    expiration_date: date


def _serialize_announcement(announcement: dict) -> dict:
    return {
        "id": str(announcement["_id"]),
        "message": announcement["message"],
        "start_date": announcement.get("start_date"),
        "expiration_date": announcement["expiration_date"],
    }


def _validated_document(payload: AnnouncementInput) -> dict:
    message = payload.message.strip()
    if not message:
        raise HTTPException(status_code=422, detail="Message cannot be blank")
    if payload.start_date and payload.start_date > payload.expiration_date:
        raise HTTPException(
            status_code=422,
            detail="Start date must be on or before the expiration date",
        )
    return {
        "message": message,
        "start_date": payload.start_date.isoformat() if payload.start_date else None,
        "expiration_date": payload.expiration_date.isoformat(),
    }


def _announcement_id(value: str) -> ObjectId:
    try:
        return ObjectId(value)
    except InvalidId as error:
        raise HTTPException(status_code=404, detail="Announcement not found") from error


@router.get("")
def get_active_announcements() -> list[dict]:
    """List announcements that have started and have not expired."""
    today = date.today().isoformat()
    active = announcements_collection.find({
        "expiration_date": {"$gte": today},
        "$or": [
            {"start_date": None},
            {"start_date": {"$lte": today}},
        ],
    }).sort("expiration_date", 1)
    return [_serialize_announcement(item) for item in active]


@router.get("/manage")
def list_announcements(request: Request) -> list[dict]:
    """List all announcements for a signed-in teacher."""
    get_authenticated_teacher(request)
    announcements = announcements_collection.find().sort(
        "expiration_date", 1
    )
    return [_serialize_announcement(item) for item in announcements]


@router.post("", status_code=201)
def create_announcement(payload: AnnouncementInput, request: Request) -> dict:
    """Create an announcement as a signed-in teacher."""
    get_authenticated_teacher(request)
    document = _validated_document(payload)
    result = announcements_collection.insert_one(document)
    return _serialize_announcement({
        "_id": result.inserted_id,
        **document,
    })


@router.put("/{announcement_id}")
def update_announcement(
    announcement_id: str,
    payload: AnnouncementInput,
    request: Request,
) -> dict:
    """Update an announcement as a signed-in teacher."""
    get_authenticated_teacher(request)
    document = _validated_document(payload)
    result = announcements_collection.update_one(
        {"_id": _announcement_id(announcement_id)},
        {"$set": document},
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Announcement not found")
    return _serialize_announcement({
        "_id": ObjectId(announcement_id),
        **document,
    })


@router.delete("/{announcement_id}")
def delete_announcement(announcement_id: str, request: Request) -> dict:
    """Delete an announcement as a signed-in teacher."""
    get_authenticated_teacher(request)
    result = announcements_collection.delete_one({
        "_id": _announcement_id(announcement_id),
    })
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Announcement not found")
    return {"message": "Announcement deleted"}
