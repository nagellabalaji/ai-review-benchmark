import os
from pathlib import Path
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)
REPORTS_DIR = BASE_DIR.parent / "reports"
REPORTS_DIR.mkdir(exist_ok=True)


class Settings(BaseModel):
    PROJECT_NAME: str = "AI Review Benchmark"
    VERSION: str = "1.0.0"
    API_PREFIX: str = "/api"
    
    # GitHub API Configuration
    GITHUB_TOKEN: str = os.getenv("GITHUB_TOKEN", "")
    
    # OpenAI API Configuration
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o")
    
    # Execution mode: "live" (calls APIs if keys present), "simulation" / "offline_deterministic" fallback
    DEFAULT_EXECUTION_MODE: str = os.getenv("EXECUTION_MODE", "auto")
    
    # Database / JSON store
    DATA_STORAGE_PATH: str = str(DATA_DIR / "benchmark_store.json")
    DATABASE_URL: str = os.getenv("DATABASE_URL", f"sqlite:///{DATA_DIR}/benchmark.db")


settings = Settings()
