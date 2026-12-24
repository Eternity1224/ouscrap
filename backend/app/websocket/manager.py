from typing import Dict, Set
from fastapi import WebSocket


class ConnectionManager:
    """Connexions WebSocket isolees par utilisateur (aucune diffusion globale)."""

    def __init__(self):
        self.rooms: Dict[int, Set[WebSocket]] = {}

    async def connect(self, ws: WebSocket, user_id: int):
        await ws.accept()
        self.rooms.setdefault(user_id, set()).add(ws)

    def disconnect(self, ws: WebSocket, user_id: int | None = None):
        if user_id is not None:
            room = self.rooms.get(user_id)
            if room:
                room.discard(ws)
                if not room:
                    self.rooms.pop(user_id, None)
            return
        for key in list(self.rooms):
            self.rooms[key].discard(ws)
            if not self.rooms[key]:
                self.rooms.pop(key, None)

    async def send_to_user(self, user_id: int, message: str):
        dead = []
        for ws in list(self.rooms.get(user_id, set())):
            try:
                await ws.send_text(message)
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.disconnect(ws, user_id)

    async def broadcast(self, message: str):
        for user_id in list(self.rooms):
            await self.send_to_user(user_id, message)


manager = ConnectionManager()
