from api.schemas.interview import ChatRequest, InterviewRequest
from lib.common.logger import logger
from api.service.interview_service import InterviewService


class InterviewController:

    def __init__(self):
        self.interview_service = InterviewService()

    async def chat(self, request: ChatRequest):
        try:
            response = await self.interview_service.chat(request.message)
            return {"message": response}
        except Exception as e:
            logger.error(f"error: {e}")
            return {"message": f"An error occurred: {e}"}

    async def chat_langchain(self, request: ChatRequest):
        try:
            response = await self.interview_service.chat_langchain(request.message)
            return {"message": response}
        except Exception as e:
            logger.error(f"error: {e}")
            return {"message": f"An error occurred: {e}"}

    async def chat_langchain_summary(self, request: InterviewRequest):
        try:
            response = await self.interview_service.chat_langchain_with_summary_context_chat_session(
                request.message, request.session_id
            )
            return response
        except Exception as e:
            logger.error(f"error: {e}")
            return {"message": f"An error occurred: {e}"}
