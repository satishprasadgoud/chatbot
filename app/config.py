import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
VECTOR_DB_DIR = os.path.join(BASE_DIR, "vector_store")

OLLAMA_BASE_URL = "https://balajiprasad.tail5f2fae.ts.net/generate"
API_KEY = "super-secret-key"

LLM_MODEL = "llama3:8b"
EMBED_MODEL = "nomic-embed-text"

CHUNK_SIZE = 500
CHUNK_OVERLAP = 120

TOP_K = 8
FETCH_K = 20

MAX_CONTEXT_CHARS = 6000
MAX_HISTORY_MESSAGES = 6

TEMPERATURE = 0.3
TOP_P = 0.9
REPEAT_PENALTY = 1.15
NUM_CTX = 4096