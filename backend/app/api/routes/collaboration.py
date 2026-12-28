import secrets
from typing import Dict, Set
from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from pydantic import BaseModel, Field
from sqlalchemy import desc
from sqlalchemy.orm import Session
from app.api.dependencies import get_current_user
from app.core.security import decode_token
from app.db.database import get_db
from app.db.models import CollabSession, User

router = APIRouter(tags=["Collaboration"])

# In-memory WebSocket room registry
_rooms: Dict[str, Set[WebSocket]] = {}


class CollabCreateRequest(BaseModel):
    title: str = Field(..., min_length=2, max_length=255)
    language: str = Field("python", max_length=50)
    code_content: str = ""


class CollabUpdateRequest(BaseModel):
    code_content: str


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
    if not payload:
        await websocket.close(code=1008)
        return

    await websocket.accept()
    room = _rooms.setdefault(session_code.upper(), set())
    room.add(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            for client in list(room):
                if client != websocket:
                    await client.send_text(data)
    except WebSocketDisconnect:
        room.discard(websocket)
        if not room:
            _rooms.pop(session_code.upper(), None)
