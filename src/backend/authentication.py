"""Authentication helpers for API routes."""

import hashlib
from datetime import datetime, timezone

from fastapi import HTTPException, Request

from .database import teacher_sessions_collection, teachers_collection


def hash_session_token(token: str) -> str:
    """Hash a session token before using it as a database key."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def get_authenticated_teacher(request: Request) -> dict:
    """Return the signed-in teacher for a valid session cookie."""
    token = request.cookies.get("session_token")
    if not token:
        raise HTTPException(status_code=401, detail="Authentication required")

    session = teacher_sessions_collection.find_one(
        {
            "_id": hash_session_token(token),
            "expires_at": {"$gt": datetime.now(timezone.utc)},
        }
    )
    if not session:
        raise HTTPException(status_code=401, detail="Authentication required")

    teacher = teachers_collection.find_one({"_id": session["username"]})
    if not teacher:
        raise HTTPException(status_code=401, detail="Authentication required")

    return teacher
