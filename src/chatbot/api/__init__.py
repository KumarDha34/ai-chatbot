"""API routes"""
from src.chatbot.api.auth import router as auth_router
from src.chatbot.api.conversations import router as conversations_router
from src.chatbot.api.chat import router as chat_router

__all__ = ["auth_router", "conversations_router", "chat_router"]