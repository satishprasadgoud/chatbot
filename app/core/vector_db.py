import os
import time
import gc
from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings
from app.config import VECTOR_DB_DIR, EMBED_MODEL


def get_persist_directory(session_id: str):
    return os.path.join(VECTOR_DB_DIR, session_id)


def get_vector_db(session_id: str):

    persist_dir = get_persist_directory(session_id)

    os.makedirs(persist_dir, exist_ok=True)

    embeddings = OllamaEmbeddings(model=EMBED_MODEL)

    return Chroma(
        collection_name=f"session_{session_id}",
        persist_directory=persist_dir,
        embedding_function=embeddings
    )


def delete_vector_collection(session_id: str):
    """
    Safely delete a session collection.
    DO NOT manually delete folder while DB is open.
    """

    try:
        persist_dir = get_persist_directory(session_id)

        if not os.path.exists(persist_dir):
            return

        embeddings = OllamaEmbeddings(model=EMBED_MODEL)

        db = Chroma(
            collection_name=f"session_{session_id}",
            persist_directory=persist_dir,
            embedding_function=embeddings
        )

        # ✅ Properly delete via Chroma API
        db.delete_collection()

        # ✅ Release DB reference
        del db
        gc.collect()

        # ✅ Small delay for Windows file unlock
        time.sleep(1)

    except Exception as e:
        print("Delete session error:", e)


def delete_all_vector_data():
    """
    Delete entire vector store safely
    """

    try:
        if not os.path.exists(VECTOR_DB_DIR):
            return

        # Delete each session properly
        for session_id in os.listdir(VECTOR_DB_DIR):
            delete_vector_collection(session_id)

        print("All vector data deleted successfully.")

    except Exception as e:
        print("Error deleting vector store:", e)