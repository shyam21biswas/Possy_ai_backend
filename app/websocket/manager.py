from fastapi import WebSocket


class ConnectionManager:
    def __init__(self) -> None:
        self.active: dict[str, WebSocket] = {}

    async def connect(self, session_id: str, websocket: WebSocket) -> None:
        await websocket.accept()
        self.active[session_id] = websocket

    def disconnect(self, session_id: str) -> None:
        self.active.pop(session_id, None)

    async def send_json(self, session_id: str, payload: dict) -> None:
        websocket = self.active.get(session_id)
        if websocket is not None:
            await websocket.send_json(payload)


manager = ConnectionManager()
