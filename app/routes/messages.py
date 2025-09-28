from fastapi import APIRouter, Query, HTTPException
from bson import ObjectId
from datetime import datetime, timezone
import app.database as bd
from app.models import MessageIn, MessageOut

database = bd
router = APIRouter()

@router.get("/rooms/{room}/messages")
async def get_messages(
    room: str, limit: int = Query(20, ge=1, le=100), before_id: str | None = Query(None)
):
    """
    Retorna mensagens de uma sala específica.
    
    Args:
        room: Nome da sala.
        limit: Número máximo de mensagens (default=20, max=100).
        before_id: Retorna mensagens anteriores ao ID fornecido.
        
    Raises:
        HTTPException 400: Se before_id não for um ObjectId válido.
    """
    query = {"room": room}
    if before_id:
        try:
            query["_id"] = {"$lt": ObjectId(before_id)}
        except Exception:
            raise HTTPException(status_code=400, detail=f"Invalid before_id format: {before_id}")

    cursor = database.db()["messages"].find(query).sort("_id", -1).limit(limit)
    docs = [MessageOut(**database.serialize(d)) async for d in cursor]
    docs.reverse()
    next_cursor = docs[0].id if docs else None
    return {"items": docs, "next_cursor": next_cursor}

@router.post("/rooms/{room}/messages", status_code=201)
async def post_message(room: str, payload: MessageIn):
    """
    Cria uma nova mensagem na sala.
    
    Args:
        room: Nome da sala.
        payload: Objeto MessageIn com username e content.
        
    Raises:
        HTTPException 400: Se a mensagem estiver vazia.
    """
    if not payload.content.strip():
        raise HTTPException(status_code=400, detail="Message content cannot be empty")
    doc = {
        "room": room,
        "username": payload.username[:50],
        "content": payload.content[:1000],
        "created_at": datetime.now(timezone.utc),
    }
    try:
        res = await database.db()["messages"].insert_one(doc)
        doc["_id"] = res.inserted_id
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao salvar mensagem: {e}")
    return MessageOut(**database.serialize(doc))
