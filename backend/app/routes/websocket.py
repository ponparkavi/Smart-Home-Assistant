from uuid import UUID

import jwt
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, status
from sqlalchemy import select

from app.core.config import get_settings
from app.db.session import SessionLocal
from app.models import User
from app.services.seed import SEED_USER_EMAIL
from app.websocket.manager import manager

router = APIRouter(tags=["realtime"])


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket) -> None:
    token = websocket.query_params.get("token")
    settings = get_settings()
    if settings.auth_disabled:
        with SessionLocal() as session:
            user = session.scalar(select(User).where(User.email == SEED_USER_EMAIL, User.is_active.is_(True)))
        if user is None:
            await websocket.close(code=status.WS_1011_INTERNAL_ERROR)
            return
        user_id = str(user.id)
    else:
        try:
            payload = jwt.decode(token or "", settings.jwt_secret, algorithms=[settings.jwt_algorithm])
            user_id = str(UUID(str(payload.get("sub"))))
        except (jwt.PyJWTError, ValueError, TypeError):
            await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
            return
    await manager.connect(user_id, websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        await manager.disconnect(user_id, websocket)
