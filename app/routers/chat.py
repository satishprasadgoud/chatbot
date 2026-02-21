from fastapi import APIRouter
from fastapi.responses import StreamingResponse
import json
from app.core.vector_db import delete_all_vector_data
from app.models.schemas import ChatRequest, ResetRequest
from app.services.llm_service import stream_response
from app.core.vector_db import get_vector_db, delete_vector_collection
from app.services.memory_service import SessionMemory
from app.config import (
    TOP_K,
    MAX_CONTEXT_CHARS,
    MAX_HISTORY_MESSAGES
)

router = APIRouter()
memory = SessionMemory()


@router.post("/chat")
async def chat(req: ChatRequest):

    # =====================================================
    # 1️⃣ SAFE HISTORY MANAGEMENT
    # =====================================================

    history = memory.get_history(req.session_id)

    if len(history) > MAX_HISTORY_MESSAGES:
        history = history[-MAX_HISTORY_MESSAGES:]

    history_text = "\n".join(
        [f"{m['role']}: {m['content']}" for m in history]
    )

    # =====================================================
    # 2️⃣ DOCUMENT RETRIEVAL (SOURCE OF TRUTH)
    # =====================================================

    context = ""
    intent_result = "general_conversation"

    try:
        db = get_vector_db(req.session_id)

        results = db.similarity_search(req.message, k=TOP_K)

        if results:
            context = "\n".join(
                [doc.page_content for doc in results]
            )

            context = context[:MAX_CONTEXT_CHARS]

            intent_result = "document_related"

            print(f"Retrieved {len(results)} document chunks")

        else:
            print("No relevant document chunks found")

    except Exception as e:
        print("Retrieval error:", e)
        context = ""
        intent_result = "general_conversation"

    # =====================================================
    # 3️⃣ TONE DETECTION (OPTIONAL BUT STABLE)
    # =====================================================

    tone_prompt = f"""
Analyze the tone of the user query.
Return only one word:
formal, friendly, emotional, professional, casual

User Query:
{req.message}
"""

    tone_result = ""

    for chunk in stream_response(tone_prompt):
        try:
            data = json.loads(chunk)
            if "response" in data:
                tone_result += data["response"]
        except:
            continue

    tone_result = tone_result.strip().lower()

    if not tone_result:
        tone_result = "professional"

    # =====================================================
    # 4️⃣ FINAL PROMPT ROUTING
    # =====================================================

    if intent_result == "document_related" and context.strip():

        enhanced_prompt = f"""
You are an advanced AI assistant analyzing an uploaded document.

Tone: {tone_result}

Document Context:
{context}

User Question:
{req.message}

Instructions:
- Answer strictly using the document content.
- If answer is not present in the document, say:
  "This information is not present in the uploaded document."
- Do NOT use general knowledge.
- Be structured and concise.
- Avoid copying context verbatim.
"""

    else:

        enhanced_prompt = f"""
You are an intelligent conversational AI assistant.

Tone: {tone_result}

Conversation History:
{history_text}

User Question:
{req.message}

Instructions:
- Use general knowledge.
- Ignore any uploaded documents.
- Be clear, structured, and concise.
- Avoid unnecessary repetition.
"""

    # =====================================================
    # 5️⃣ STREAM RESPONSE
    # =====================================================

    async def generate():
        full_response = ""

        for chunk in stream_response(enhanced_prompt):
            try:
                data = json.loads(chunk)
                if "response" in data:
                    token = data["response"]
                    full_response += token
                    yield token
            except:
                continue

        memory.add_message(req.session_id, "user", req.message)
        memory.add_message(req.session_id, "assistant", full_response)

    print("CHAT SESSION:", req.session_id)
    print("Intent:", intent_result)

    return StreamingResponse(generate(), media_type="text/plain")


@router.post("/reset")
def reset(req: ResetRequest):
    memory.reset_session(req.session_id)
    delete_vector_collection(req.session_id)
    return {"status": "Session reset successful"}


@router.post("/delete-all")
def delete_all():

    # Clear all memory
    memory.reset_all_sessions()

    # Delete entire vector store
    delete_all_vector_data()

    return {"status": "All chats and vector data deleted successfully"}