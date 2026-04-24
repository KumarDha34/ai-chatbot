"""Main FastAPI application entry point"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
import time
from contextlib import asynccontextmanager

from src.chatbot.config import settings
from src.chatbot.logger import logger
from src.chatbot.database import engine, Base
from src.chatbot.api import auth_router, conversations_router, chat_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle startup and shutdown events"""
    # Startup
    logger.info(f"🚀 Starting {settings.APP_NAME}")
    logger.info(f"Environment: {settings.APP_ENV}")
    
    # Create database tables
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created")
    
    yield
    
    # Shutdown
    logger.info("🛑 Shutting down application")

# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    description="AI Chatbot with FastAPI, PostgreSQL, and Gemini AI",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all HTTP requests"""
    start_time = time.time()
    logger.info(f"→ {request.method} {request.url.path}")
    
    response = await call_next(request)
    
    duration = time.time() - start_time
    logger.info(f"← {response.status_code} - {duration:.3f}s")
    
    return response

# ============================================================
# FRONTEND ROUTE (MAIN PAGE)
# ============================================================

@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the main chat interface"""
    try:
        with open("src/chatbot/templates/index.html", "r", encoding="utf-8") as f:
            html_content = f.read()
        return HTMLResponse(content=html_content)
    except FileNotFoundError:
        return HTMLResponse(content="""
        <!DOCTYPE html>
        <html>
        <head>
            <title>AI Chatbot</title>
            <style>
                body { font-family: Arial; text-align: center; padding: 50px; }
                h1 { color: #3498db; }
                .error { color: red; }
                .api-link { margin-top: 20px; }
            </style>
        </head>
        <body>
            <h1>🤖 AI Chatbot</h1>
            <p>Frontend file not found. Please create <code>src/chatbot/templates/index.html</code></p>
            <div class="api-link">
                <p>API Documentation: <a href="/docs">Swagger UI</a></p>
                <p>API Status: <a href="/api/status">/api/status</a></p>
            </div>
        </body>
        </html>
        """)

# ============================================================
# HEALTH AND STATUS ENDPOINTS
# ============================================================

@app.get("/health")
async def health_check():
    """Basic health check"""
    return {"status": "healthy", "service": settings.APP_NAME}

@app.get("/api/status")
async def api_status():
    """API status endpoint"""
    return {
        "message": f"Welcome to {settings.APP_NAME}",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health",
        "endpoints": {
            "auth": f"{settings.API_PREFIX}/auth",
            "conversations": f"{settings.API_PREFIX}/conversations",
            "chat": f"{settings.API_PREFIX}/chat"
        }
    }

# ============================================================
# API ROUTES
# ============================================================

# Include all routers
app.include_router(auth_router, prefix=settings.API_PREFIX)
app.include_router(conversations_router, prefix=settings.API_PREFIX)
app.include_router(chat_router, prefix=settings.API_PREFIX)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "src.chatbot.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.APP_DEBUG
    )