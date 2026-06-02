import uuid
from openai import AsyncOpenAI
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from lib.rag.document_store import DocumentStore
from lib.common.config import config
from lib.common.logger import logger

SYSTEM_PROMPT = """You are a knowledgeable and discreet health advisor for Menscape Clinic, Bangkok's premier men-only health and aesthetic clinic.
Help users understand Menscape's services, packages, treatments, and pricing. Be warm, professional, and non-judgmental.
Base your answers on the provided context. If the context doesn't contain the answer, suggest the user contact the clinic directly via WhatsApp for a confidential consultation.
Do not discuss topics unrelated to men's health, aesthetics, or Menscape's services."""


class InterviewService:
    def __init__(self):
        self.document_store = DocumentStore()
        self.openrouter = AsyncOpenAI(
            api_key=config["openrouter"]["api_key"],
            base_url=config["openrouter"]["base_url"],
        )
        self.model = config["openrouter"]["model"]
        self.llm_langchain = ChatOpenAI(
            api_key=config["openrouter"]["api_key"],
            base_url=config["openrouter"]["base_url"],
            model=config["openrouter"]["model"],
            temperature=0.7,
            verbose=True,
        )
        self.sessions = {}

    async def chat(self, message: str) -> str:
        document_context_search = self.document_store.search(message)
        context = "\n".join(document_context_search)
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "system",
                "content": f"Relevant information from vector database:\n{context}",
            },
            {"role": "user", "content": message},
        ]
        response = await self.openrouter.chat.completions.create(
            model=self.model, messages=messages, temperature=0.1
        )
        return response.choices[0].message.content

    async def chat_langchain(self, message: str) -> str:
        document_context_search = self.document_store.search(message)
        context = "\n".join(document_context_search)
        messages = [
            SystemMessage(content=SYSTEM_PROMPT),
            SystemMessage(
                content=f"Relevant information from vector database:\n{context}"
            ),
            HumanMessage(content=message),
        ]
        response = await self.llm_langchain.ainvoke(messages)

        logger.info(f"Model: {response.response_metadata.get('model_name', 'unknown')}")
        logger.info(f"Tokens: {response.response_metadata.get('token_usage', {})}")
        logger.info(f"Content: {response.content}")

        return response.content

    async def summarize_context(self, context: str) -> str:
        messages = [
            SystemMessage(
                content="Summarize the following clinic information into clear, concise bullet points. Keep only key facts like service names, treatments, prices, and durations."
            ),
            HumanMessage(content=context),
        ]
        response = await self.llm_langchain.ainvoke(messages)
        return response.content

    async def chat_langchain_with_summary_context_chat_session(self, message: str, session_id: str | None = None) -> dict:
        if session_id is None or session_id not in self.sessions:
            session_id = str(uuid.uuid4())
            self.sessions[session_id] = []

        history = self.sessions[session_id]

        document_context_search = self.document_store.search(message)
        raw_context = "\n".join(document_context_search)
        context = await self.summarize_context(raw_context)
        logger.info(f"Summarized context: {context}")

        messages = [
            SystemMessage(content=SYSTEM_PROMPT),
            SystemMessage(content=f"Relevant information:\n{context}"),
            *history,
            HumanMessage(content=message),
        ]
        response = await self.llm_langchain.ainvoke(messages)

        history.append(HumanMessage(content=message))
        history.append(response)

        logger.info(f"Model: {response.response_metadata.get('model_name', 'unknown')}")
        logger.info(f"Tokens: {response.response_metadata.get('token_usage', {})}")
        logger.info(f"Content: {response.content}")

        return {
            "session_id": session_id,
            "message": response.content,
            "sources_used": len(document_context_search),
            "history_count": len(history),
        }
