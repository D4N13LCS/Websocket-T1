from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from datetime import datetime, timezone
import app.database as bd
import app.ws_manager as ws

database = bd
router = APIRouter()
manager = ws.manager

@router.websocket("/ws/{room}")
async def ws_room(ws: WebSocket, room: str):
    """
    WebSocket para enviar/receber mensagens de uma sala.
    
    - Envia histórico inicial (últimas 20 mensagens).
    - Recebe mensagens do cliente e salva no banco.
    - Broadcast para todos os participantes da sala.
    """
    await manager.connect(room, ws)
    try:
        # histórico inicial
        cursor = database.db()["messages"].find({"room": room}).sort("_id", -1).limit(20)
        items = [database.serialize(d) async for d in cursor]
        items.reverse()
        await ws.send_json({"type": "history", "items": items})

        while True:
            try:
                payload = await ws.receive_json()
            except Exception as e:
                await ws.send_json({"type": "error", "detail": f"Invalid payload: {e}"})
                continue

            username = str(payload.get("username", "anon"))[:50]
            content = str(payload.get("content", "")).strip()
            if not content:
                await ws.send_json({"type": "error", "detail": "Message content cannot be empty"})
                continue

            doc = {
                "room": room,
                "username": username,
                "content": content,
                "created_at": datetime.now(timezone.utc),
            }
            try:
                res = await database.db()["messages"].insert_one(doc)
                doc["_id"] = res.inserted_id
                await manager.broadcast(room, {"type": "message", "item": database.serialize(doc)})
            except Exception as e:
                await ws.send_json({"type": "error", "detail": f"Failed to save message: {e}"})
    except WebSocketDisconnect:
        manager.disconnect(room, ws)
