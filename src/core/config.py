import os
from pathlib import Path
from dotenv import load_dotenv

# Load ~/.env first (global safe credentials), then project .env
home_env = Path.home() / ".env"
if home_env.exists():
    load_dotenv(home_env)

project_root = Path(__file__).resolve().parent.parent.parent
project_env = project_root / ".env"
if project_env.exists():
    load_dotenv(project_env, override=True)


class Settings:
    PROJECT_ROOT: Path = project_root
    OBSIDIAN_VAULT_PATH: Path = project_root / os.getenv("OBSIDIAN_VAULT_PATH", "obsidian_vault")

    # Upstage Solar API (Level 2 Frontier Reasoning)
    UPSTAGE_API_KEY: str = os.getenv("UPSTAGE_API_KEY", "")
    UPSTAGE_BASE_URL: str = os.getenv("UPSTAGE_BASE_URL", "https://api.upstage.ai/v1/solar")
    UPSTAGE_MODEL: str = os.getenv("UPSTAGE_MODEL", "solar-pro")

    # Local Ollama on RTX 3070 8GB (Level 1 Air-Gapped Security & Cost Optimization)
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_SLM_MODEL: str = os.getenv("OLLAMA_SLM_MODEL", "qwen2.5:7b-instruct-q4_K_M")
    OLLAMA_VLM_MODEL: str = os.getenv("OLLAMA_VLM_MODEL", "llama3.2-vision:11b-instruct-q4_K_M")
    GPU_VRAM_LIMIT_GB: float = float(os.getenv("GPU_VRAM_LIMIT_GB", "8.0"))

    # Hybrid Databases
    SQLITE_DB_PATH: Path = project_root / os.getenv("SQLITE_DB_PATH", "data/sqlite/enterprise.db")
    CHROMA_PERSIST_DIR: Path = project_root / os.getenv("CHROMA_PERSIST_DIR", "data/chroma")
    NEO4J_URI: str = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    NEO4J_USER: str = os.getenv("NEO4J_USER", "neo4j")
    NEO4J_PASSWORD: str = os.getenv("NEO4J_PASSWORD", "agentic_password")
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")

    # FinOps Budget
    DAILY_TOKEN_BUDGET_USD: float = float(os.getenv("DAILY_TOKEN_BUDGET_USD", "15.0"))

    # Web Server
    WEB_HOST: str = os.getenv("WEB_HOST", "127.0.0.1")
    WEB_PORT: int = int(os.getenv("WEB_PORT", "8080"))


settings = Settings()
