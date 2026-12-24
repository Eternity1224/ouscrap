from app.websocket.manager import manager


async def notify_new_document(user_id: int | None, title: str):
    if user_id is None:
        return
    await manager.send_to_user(user_id, f"Nouveau document : {title}")
