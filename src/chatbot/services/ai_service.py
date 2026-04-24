"""AI Service - Auto-Detect Gemini Model"""
import google.generativeai as genai
from src.chatbot.config import settings
from src.chatbot.logger import logger

# Configure Gemini
genai.configure(api_key=settings.GEMINI_API_KEY)

# Auto-detect available model
def find_working_model():
    """Find the first working model"""
    try:
        for model in genai.list_models():
            if 'generateContent' in model.supported_generation_methods:
                # Test the model
                test_model = genai.GenerativeModel(model.name)
                try:
                    test_model.generate_content("test")
                    logger.info(f"✅ Found working model: {model.name}")
                    return model.name
                except:
                    continue
    except Exception as e:
        logger.error(f"Error finding model: {e}")
    return None

MODEL_NAME = find_working_model()

if MODEL_NAME:
    model = genai.GenerativeModel(MODEL_NAME)
    MODEL_WORKING = True
    logger.info(f"✅ Gemini model ready: {MODEL_NAME}")
else:
    model = None
    MODEL_WORKING = False
    logger.error("❌ No working Gemini model found")

async def get_ai_response(message: str, conversation_history: list = None) -> str:
    """Get REAL AI response for ANY question"""
    
    if not MODEL_WORKING:
        return "AI model not available. Please check your API key."
    
    try:
        # Build conversation context
        chat = model.start_chat(history=[])
        
        # Add conversation history for context
        if conversation_history:
            for msg in conversation_history[-10:]:
                role = "user" if msg.role == "user" else "model"
                chat.history.append({
                    "role": role,
                    "parts": [msg.content]
                })
        
        # Get response
        response = chat.send_message(message)
        return response.text
        
    except Exception as e:
        logger.error(f"Gemini error: {e}")
        return f"Error: {str(e)}"

async def get_streaming_response(message: str, conversation_history: list = None):
    """Stream response word by word"""
    if not MODEL_WORKING:
        yield "AI model not available"
        return
    
    try:
        chat = model.start_chat(history=[])
        
        if conversation_history:
            for msg in conversation_history[-10:]:
                role = "user" if msg.role == "user" else "model"
                chat.history.append({
                    "role": role,
                    "parts": [msg.content]
                })
        
        response = chat.send_message(message, stream=True)
        
        for chunk in response:
            if chunk.text:
                yield chunk.text
                
    except Exception as e:
        logger.error(f"Streaming error: {e}")
        yield f"Error: {str(e)}"