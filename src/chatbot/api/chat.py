"""Chat routes for AI conversations"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from src.chatbot.database import get_db
from src.chatbot.models.conversation import Conversation
from src.chatbot.models.message import Message
from src.chatbot.schemas.message import ChatRequest, ChatResponse, MessageResponse
from src.chatbot.core.dependencies import get_current_user
from src.chatbot.models.user import User
from src.chatbot.services.ai_service import get_ai_response

router = APIRouter(prefix="/chat", tags=["Chat"])

@router.post("/send", response_model=ChatResponse)
async def send_message(
    chat_request: ChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Send a message and get AI response"""
    
    # Verify conversation belongs to user
    conversation = db.query(Conversation).filter(
        Conversation.id == chat_request.conversation_id,
        Conversation.user_id == current_user.id,
        Conversation.is_active == True
    ).first()
    
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    # Save user message
    user_message = Message(
        conversation_id=chat_request.conversation_id,
        role="user",
        content=chat_request.message
    )
    db.add(user_message)
    db.commit()
    db.refresh(user_message)
    
    # Get conversation history for context
    history = db.query(Message).filter(
        Message.conversation_id == chat_request.conversation_id
    ).order_by(Message.created_at).all()
    
    # Get AI response
    ai_response_text = await get_ai_response(chat_request.message, history)
    
    # Save AI message
    ai_message = Message(
        conversation_id=chat_request.conversation_id,
        role="assistant",
        content=ai_response_text
    )
    db.add(ai_message)
    db.commit()
    db.refresh(ai_message)
    
    # Update conversation timestamp
    conversation.updated_at = ai_message.created_at
    db.commit()
    
    return ChatResponse(
        response=ai_response_text,
        message_id=ai_message.id
    )

@router.get("/history/{conversation_id}", response_model=List[MessageResponse])
def get_chat_history(
    conversation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    skip: int = 0,
    limit: int = 100
):
    """Get chat history for a conversation"""
    
    # Verify conversation belongs to user
    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_id,
        Conversation.user_id == current_user.id
    ).first()
    
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    messages = db.query(Message).filter(
        Message.conversation_id == conversation_id
    ).order_by(Message.created_at).offset(skip).limit(limit).all()
    
    return messages