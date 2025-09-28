from motor.motor_asyncio import AsyncIOMotorClient
from app.config import settings
from datetime import datetime, timezone
from typing import Optional

_client: Optional[AsyncIOMotorClient] = None

def db():
    """
    Retorna a instância do banco de dados MongoDB.
    Inicializa a conexão caso ainda não exista.
    
    Raises:
        RuntimeError: se MONGO_URL não estiver definido nas configurações.
    """
    global _client
    if _client is None:
        if not settings.MONGO_URL:
            raise RuntimeError("Defina MONGO_URL no .env (string do MongoDB Atlas).")
        try:
            _client = AsyncIOMotorClient(settings.MONGO_URL)
        except Exception as e:
            raise RuntimeError(f"Falha ao conectar ao MongoDB: {e}")
    return _client[settings.MONGO_DB]

def iso(dt: datetime) -> str:
    """
    Converte um datetime em ISO formatado com timezone UTC.
    """
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.isoformat()

def serialize(doc: dict) -> dict:
    """
    Serializa documentos MongoDB para JSON.
    Converte ObjectId para string e datetime para ISO string.
    """
    d = dict(doc)
    if "_id" in d:
        d["_id"] = str(d["_id"])
    if "created_at" in d and isinstance(d["created_at"], datetime):
        d["created_at"] = iso(d["created_at"])
    return d
