"""
Authentication endpoints for the High School Management System API
"""

import secrets
from datetime import datetime, timedelta, timezone
from typing import Dict, Any

from fastapi import APIRouter, HTTPException, Request, Response
from pydantic import BaseModel

from ..authentication import get_authenticated_teacher, hash_session_token
from ..database import teacher_sessions_collection, teachers_collection, verify_password

router = APIRouter(
    prefix="/auth",
    tags=["auth"]
)


class LoginRequest(BaseModel):
    """Credentials submitted by a teacher."""

    username: str
    password: str


@router.post("/login")
def login(
    credentials: LoginRequest,
    request: Request,
    response: Response,
) -> Dict[str, Any]:
    """Login a teacher account"""
    # Find the teacher in the database
    teacher = teachers_collection.find_one({"_id": credentials.username})

    # Verify password using Argon2 verifier from database.py
    if not teacher or not verify_password(
        teacher.get("password", ""), credentials.password
    ):
        raise HTTPException(
            status_code=401, detail="Invalid username or password")

    token = secrets.token_urlsafe(32)
    teacher_sessions_collection.insert_one({
        "_id": hash_session_token(token),
        "username": teacher["username"],
        "expires_at": datetime.now(timezone.utc) + timedelta(hours=12),
    })
    response.set_cookie(
        key="session_token",
        value=token,
        httponly=True,
        secure=request.url.scheme == "https",
        samesite="lax",
        max_age=12 * 60 * 60,
        path="/",
    )

    return {
        "username": teacher["username"],
        "display_name": teacher["display_name"],
        "role": teacher["role"]
    }


@router.get("/check-session")
def check_session(request: Request) -> Dict[str, Any]:
    """Return the signed-in teacher associated with the session cookie."""
    teacher = get_authenticated_teacher(request)

    return {
        "username": teacher["username"],
        "display_name": teacher["display_name"],
        "role": teacher["role"]
    }


@router.post("/logout")
def logout(request: Request, response: Response) -> Dict[str, str]:
    """Invalidate the current session and clear its cookie."""
    token = request.cookies.get("session_token")
    if token:
        teacher_sessions_collection.delete_one(
            {"_id": hash_session_token(token)}
        )

    response.delete_cookie(
        key="session_token",
        httponly=True,
        secure=request.url.scheme == "https",
        samesite="lax",
        path="/",
    )
    return {"message": "Logged out"}
