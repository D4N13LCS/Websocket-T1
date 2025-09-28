from pydantic import BaseModel, Field
from datetime import datetime


class MessageIn(BaseModel):
    username: str = Field(..., max_length=50)
    content: str = Field(..., min_length=1, max_length=1000)  # não permite vazio


class MessageOut(BaseModel):
    id: str = Field(..., alias="_id")
    room: str
    username: str
    content: str
    created_at: datetime

    class Config:
        populate_by_name = True
        from_attributes = True
