from fastapi import WebSocket
from typing import Dict, Set

class WSManager:
    """
    Gerencia conexões WebSocket por sala.
    Permite conectar, desconectar e enviar mensagens para todos os participantes da sala.
    """
    def __init__(self):
        self.rooms: Dict[str, Set[WebSocket]] = {}

    async def connect(self, room: str, ws: WebSocket):
        """
        Adiciona uma conexão WebSocket à sala.
        Aceita a conexão antes de adicionar.
        """
        await ws.accept()
        self.rooms.setdefault(room, set()).add(ws)

    def disconnect(self, room: str, ws: WebSocket):
        """
        Remove uma conexão WebSocket da sala.
        Se a sala ficar vazia, remove a sala do dicionário.
        """
        conns = self.rooms.get(room)
        if conns and ws in conns:
            conns.remove(ws)
            if not conns:
                self.rooms.pop(room, None)

    async def broadcast(self, room: str, payload: dict):
        """
        Envia uma mensagem para todos os WebSockets conectados à sala.
        Remove automaticamente conexões inválidas.
        """
        for ws in list(self.rooms.get(room, [])):
            try:
                await ws.send_json(payload)
            except Exception as e:
                print(f"Erro ao enviar mensagem para {room}: {e}")
                self.disconnect(room, ws)

manager = WSManager()
