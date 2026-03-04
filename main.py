"""
Main FastAPI application for the Technical Interview Platform
Phase 1: MVP - Basic Question Flow
"""

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, JSONResponse
from contextlib import asynccontextmanager
import logging
import os
from datetime import datetime

from database import init_db, get_db_context
from database.sample_data import create_sample_questions
from database.models import Session as SessionModel

# Import routers
from routers import session, question, admin, anti_cheat

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    # Startup
    logger.info("Initializing database...")
    init_db()
    
    # Create sample data if database is empty
    with get_db_context() as db:
        if db.query(SessionModel).first() is None:
            logger.info("Creating sample questions...")
            create_sample_questions(db)
            logger.info("Sample questions created successfully")
    
    logger.info("Application startup complete")
    yield
    # Shutdown
    logger.info("Application shutdown")

# Create FastAPI app
app = FastAPI(
    title="Technical Interview Platform",
    description="Phase 1 MVP - Basic Question Flow",
    version="1.0.0",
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

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Setup templates
templates = Jinja2Templates(directory="templates")

# Include routers
app.include_router(session.router, prefix="/api/session", tags=["Session"])
app.include_router(question.router, prefix="/api/question", tags=["Question"])
app.include_router(question.answer_router, prefix="/api/answer", tags=["Answer"])
app.include_router(admin.router, prefix="/api/admin", tags=["Admin"])
app.include_router(anti_cheat.router, prefix="/api/anti-cheat", tags=["Anti-Cheat"])

@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    """Root endpoint - redirect to start page"""
    return templates.TemplateResponse("candidate/start.html", {"request": request})

@app.get("/question", response_class=HTMLResponse)
async def question_page(request: Request):
    """Question display page"""
    session_id = request.query_params.get('session_id')
    if not session_id:
        return templates.TemplateResponse("candidate/start.html", {"request": request})
    
    return templates.TemplateResponse("candidate/question.html", {"request": request, "session_id": session_id})

@app.get("/complete", response_class=HTMLResponse)
async def complete_page(request: Request):
    """Completion page"""
    session_id = request.query_params.get('session_id')
    return templates.TemplateResponse("candidate/complete.html", {"request": request, "session_id": session_id})

@app.get("/admin", response_class=HTMLResponse)
async def admin_dashboard(request: Request):
    """Admin dashboard root"""
    return templates.TemplateResponse("admin/dashboard.html", {"request": request})

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )