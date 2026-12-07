from dotenv import load_dotenv
from pydantic_settings import BaseSettings

load_dotenv(override=True)

class Settings(BaseSettings):
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-3.8-flash"
    EMBEDDING_MODEL: str = "models/text-embedding-004"
    CHROMA_PERSIST_DIR: str = "./data/chroma_db"
    MOODLE_URL: str = "http://localhost:8080"
    MOODLE_TOKEN: str = ""
    MOODLE_CATEGORY_ID: int = 1

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()