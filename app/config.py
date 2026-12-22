"""Configuración: todo lo que cambia entre máquinas sale del archivo .env."""
import os
from pathlib import Path

from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parent.parent
load_dotenv(RAIZ / ".env")
os.environ.setdefault("PYDANTIC_AI_NO_BANNER", "1")
os.environ.setdefault("PYDANTIC_AI_NO_VERSION_CHECK", "1")

MODEL = os.getenv("MODEL", "deepseek/deepseek-v4.1-flash")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "google/embeddinggemma-2")
CARPETA_CONOCIMIENTO = RAIZ / "conocimiento"
CARPETA_CHROMA = RAIZ / ".cache" / "chroma"
MAX_LLAMADAS_AL_MODELO = 6  # límite del agentic loop por mensaje


def api_key() -> str:
    key = os.getenv("OPENROUTER_API_KEY")
    if not key:
        raise RuntimeError("Falta OPENROUTER_API_KEY. Copia .env.example como .env y pega el key del taller")
    return key
