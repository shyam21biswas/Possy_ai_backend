import json
from uuid import UUID

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.database import SessionLocal
from app.services.cache import OutlineCache
from app.services.outline_service import OutlineService
from app.websocket.manager import manager

router = APIRouter(tags=["websocket"])


@router.websocket("/ws/{session_id}")
async def websocket_session(websocket: WebSocket, session_id: str) -> None:
    await manager.connect(session_id, websocket)
    cache = OutlineCache()

    try:
        outline_id = websocket.query_params.get("outline_id") or cache.get_session_outline(session_id)
        if outline_id:
            await _push_outline(session_id, UUID(outline_id))
        else:
            await manager.send_json(session_id, {"type": "init", "session_id": session_id, "outline": None})

        while True:
            message = await websocket.receive_text()
            if message == "ping":
                await manager.send_json(session_id, {"type": "pong"})
                continue

            try:
                payload = json.loads(message)
            except json.JSONDecodeError:
                await manager.send_json(session_id, {"type": "error", "message": "Invalid JSON"})
                continue

            if payload.get("type") == "ping":
                await manager.send_json(session_id, {"type": "pong"})
            elif payload.get("type") == "set_outline" and payload.get("outline_id"):
                cache.bind_session_outline(session_id, payload["outline_id"])
                await _push_outline(session_id, UUID(payload["outline_id"]))
            else:
                await manager.send_json(session_id, {"type": "ack"})
    except WebSocketDisconnect:
        manager.disconnect(session_id)


async def _push_outline(session_id: str, outline_id: UUID) -> None:
    db = SessionLocal()
    try:
        outline = OutlineService(db).get_outline(outline_id)
        await manager.send_json(
            session_id,
            {
                "type": "init",
                "session_id": session_id,
                "outline": outline.model_dump(mode="json") if outline else None,
            },
        )
    finally:
        db.close()
