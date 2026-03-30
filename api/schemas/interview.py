from pydantic import BaseModel


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    message: str


class InterviewRequest(BaseModel):
    message: str
    session_id: str | None = None


class InterviewResponse(BaseModel):
    session_id: str
    message: str
    sources_used: int
    history_count: int
