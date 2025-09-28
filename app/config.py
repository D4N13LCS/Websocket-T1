from pydantic_settings import BaseSettings
from pydantic import Field
from pathlib import Path

class Settings(BaseSettings):
    MONGO_URL: str = Field("mongodb://mongo:27017", alias="MONGO_URL")
    MONGO_DB: str = Field("faculdade", alias="MONGO_DB")
    APP_NAME: str = Field("FastAPI + Mongo", alias="APP_NAME")
    BASE_DIR: Path = Field(default_factory=lambda: Path(__file__).resolve().parent)
    ROOT: Path = Field(default_factory=lambda: Path(__file__).resolve().parents[1])


    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()