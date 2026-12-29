import asyncio
import logging
import secrets
from typing import Dict, Set
from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from pydantic import BaseModel, Field
from sqlalchemy import desc
from sqlalchemy.orm import Session
from app.api.dependencies import get_current_user
from app.core.config import settings
from app.core.security import decode_token
from app.db.database import SessionLocal, get_db
from app.db.models import CollabSession, User

logger = logging.getLogger("logisycript.collab")
router = APIRouter(tags=["Collaboration"])

# Local WebSocket connections per room; Redis Pub/Sub bridges multiple workers when available
_rooms: Dict[str, Set[WebSocket]] = {}


class CollabCreateRequest(BaseModel):
    title: str = Field(..., min_length=2, max_length=255)
    language: str = Field("python", max_length=50)
    code_content: str = ""


class CollabUpdateRequest(BaseModel):
    code_content: str


def _get_redis_client():
    if not settings.REDIS_URL:
        return None
    try:
        import redis.asyncio as aioredis
        return aioredis.from_url(settings.REDIS_URL, decode_responses=True)
    except Exception:
        return None


@router.post("/collab/sessions")
async def create_session(
    payload: CollabCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    code = secrets.token_hex(4).upper()
    session = CollabSession(
        session_code=code,
        title=payload.title.strip(),
        language=payload.language,
        code_content=payload.code_content,
        owner_id=current_user.id,
        participant_ids=[current_user.id],
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return {
        "id": session.id,
        "session_code": session.session_code,
        "title": session.title,
        "language": session.language,
        "code_content": session.code_content,
        "owner_id": session.owner_id,
        "created_at": session.created_at,
    }


@router.get("/collab/sessions")
async def list_sessions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    sessions = (
        db.query(CollabSession)
        .filter(CollabSession.is_active == True)  # noqa: E712
        .order_by(desc(CollabSession.created_at))
        .limit(30)
        .all()
    )
    return [
        {
            "id": s.id,
            "session_code": s.session_code,
            "title": s.title,
            "language": s.language,
            "owner_id": s.owner_id,
            "participants_count": len(s.participant_ids or []),
            "created_at": s.created_at,
        }
        for s in sessions
        if s.owner_id == current_user.id or current_user.id in (s.participant_ids or [])
    ]


@router.get("/collab/sessions/{session_code}")
async def get_session(
    session_code: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session = db.query(CollabSession).filter(CollabSession.session_code == session_code.upper()).first()
    if not session:
        raise HTTPException(status_code=404, detail="Collaboration session not found")

    participants = list(session.participant_ids or [])
    if current_user.id not in participants:
        participants.append(current_user.id)
        session.participant_ids = participants
        db.commit()

    return {
        "id": session.id,
        "session_code": session.session_code,
        "title": session.title,
        "language": session.language,
        "code_content": session.code_content,
        "owner_id": session.owner_id,
        "participant_ids": participants,
    }


@router.put("/collab/sessions/{session_code}")
async def update_session_code(
    session_code: str,
    payload: CollabUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session = db.query(CollabSession).filter(CollabSession.session_code == session_code.upper()).first()
    if not session:
        raise HTTPException(status_code=404, detail="Collaboration session not found")
    if session.owner_id != current_user.id and current_user.id not in (session.participant_ids or []):
        raise HTTPException(status_code=403, detail="Not a participant in this session")
    session.code_content = payload.code_content
    db.commit()
    return {"message": "Session saved"}


@router.websocket("/ws/collab/{session_code}")
async def collab_websocket(websocket: WebSocket, session_code: str, token: str = ""):
    payload = decode_token(token, expected_type="access")
    if not payload or not payload.get("sub"):
        await websocket.close(code=1008)
        return

    try:
        user_id = int(payload["sub"])
    except (TypeError, ValueError):
        await websocket.close(code=1008)
        return

    room_key = session_code.upper()
    db = SessionLocal()
    try:
        session = db.query(CollabSession).filter(CollabSession.session_code == room_key, CollabSession.is_active == True).first()  # noqa: E712
        if not session or (session.owner_id != user_id and user_id not in (session.participant_ids or [])):
            await websocket.close(code=1008)
            return
    finally:
        db.close()

    await websocket.accept()
    room = _rooms.setdefault(room_key, set())
    room.add(websocket)

    # Optional Redis Pub/Sub bridge for multi-worker deployments
    redis_client = _get_redis_client()
    pubsub = None
    reader_task = None
    channel_name = f"collab:{room_key}"
    if redis_client is not None:
        try:
            await redis_client.ping()
            pubsub = redis_client.pubsub()
            await pubsub.subscribe(channel_name)

            async def _redis_listener():
                async for msg in pubsub.listen():
                    if msg.get("type") == "message":
                        data = msg.get("data", "")
                        if isinstance(data, str) and not data.startswith(f"{user_id}:"):
                            _, content = data.split(":", 1) if ":" in data else ("", data)
                            await websocket.send_text(content)

            reader_task = asyncio.create_task(_redis_listener())
        except Exception:
            redis_client = None
            pubsub = None

    try:
        while True:
            data = await websocket.receive_text()
            if redis_client is not None and pubsub is not None:
                await redis_client.publish(channel_name, f"{user_id}:{data}")
            else:
                for client in list(room):
                    if client != websocket:
                        await client.send_text(data)
    except WebSocketDisconnect:
        pass
    finally:
        room.discard(websocket)
        if not room:
            _rooms.pop(room_key, None)
        if reader_task is not None:
            reader_task.cancel()
        if pubsub is not None:
            await pubsub.unsubscribe(channel_name)
            await pubsub.close()
        if redis_client is not None:
            await redis_client.close()
