from fastapi import APIRouter
from api.controller.interview_controller import InterviewController
from api.schemas.interview import ChatRequest, ChatResponse, InterviewRequest, InterviewResponse

router = APIRouter()
controller = InterviewController()


@router.post("/chat", response_model=ChatResponse)
async def chat(body: ChatRequest):
    """Basic chat using AsyncOpenAI directly"""
    return await controller.chat(body)


@router.post("/chat-langchain", response_model=ChatResponse)
async def chat_langchain(body: ChatRequest):
    """Chat using LangChain"""
    return await controller.chat_langchain(body)


@router.post("/chat-langchain-summary", response_model=InterviewResponse)
async def chat_langchain_summary(body: InterviewRequest):
    """Chat using LangChain with summarized context and session history"""
    return await controller.chat_langchain_summary(body)
