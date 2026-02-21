from pydantic import BaseModel

class ChatRequest(BaseModel):
    session_id: str
    message: str

class ChatResponse(BaseModel):
    response: str

class SessionResponse(BaseModel):
    session_id: str
    
class ResetRequest(BaseModel):
    session_id: str