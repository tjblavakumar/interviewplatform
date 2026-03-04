"""
Session management router for the Technical Interview Platform
Handles session creation, status checking, and basic session operations
"""

from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks, Form
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import secrets
import string
import json
from typing import Optional

from database import get_db
from database.models import Session as SessionModel, Question, Answer, AntiCheatLog
from services.question_generator import QuestionGenerator

router = APIRouter()

def generate_session_id(length: int = 8) -> str:
    """Generate a unique session ID"""
    characters = string.ascii_uppercase + string.digits
    return ''.join(secrets.choice(characters) for _ in range(length))

@router.post("/create")
async def create_session(
    background_tasks: BackgroundTasks,
    candidate_name: str = Form(...),
    db: Session = Depends(get_db)
):
    """Create a new interview session"""
    try:
        # Generate unique session ID
        session_id = generate_session_id()
        while db.query(SessionModel).filter(SessionModel.session_id == session_id).first():
            session_id = generate_session_id()
        
        # Create session
        session = SessionModel(
            session_id=session_id,
            candidate_name=candidate_name,
            status='active',
            created_at=datetime.utcnow()
        )
        
        db.add(session)
        db.commit()
        db.refresh(session)
        
        # Pre-load a question for the session
        background_tasks.add_task(preload_question, session_id, db)
        
        return {
            "session_id": session_id,
            "candidate_name": candidate_name,
            "created_at": session.created_at.isoformat(),
            "status": "active"
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to create session: {str(e)}")

async def preload_question(session_id: str, db: Session):
    """Pre-load a question for the session in the background"""
    try:
        generator = QuestionGenerator(db)
        question = generator.get_random_question()
        
        if question:
            session = db.query(SessionModel).filter(SessionModel.session_id == session_id).first()
            if session:
                session.current_question_id = question.id
                db.commit()
    except Exception as e:
        # Log error but don't fail the session creation
        print(f"Error preloading question: {e}")

@router.get("/{session_id}/status")
async def get_session_status(session_id: str, db: Session = Depends(get_db)):
    """Get current session status"""
    session = db.query(SessionModel).filter(SessionModel.session_id == session_id).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Get current question if exists
    current_question = None
    if session.current_question_id:
        question = db.query(Question).filter(Question.id == session.current_question_id).first()
        if question:
            current_question = {
                "id": question.id,
                "category": question.category,
                "title": question.title,
                "description": question.description,
                "time_limit_minutes": question.time_limit_minutes
            }
    
    # Get session statistics
    answers = db.query(Answer).filter(Answer.session_id == session_id).all()
    
    return {
        "session_id": session.session_id,
        "candidate_name": session.candidate_name,
        "status": session.status,
        "created_at": session.created_at.isoformat(),
        "current_question": current_question,
        "total_questions": len(answers),
        "total_tab_switches": session.total_tab_switches,
        "total_copy_paste_attempts": session.total_copy_paste_attempts
    }

@router.get("/{session_id}/questions/completed")
async def get_completed_questions(session_id: str, db: Session = Depends(get_db)):
    """Get list of completed questions for a session"""
    session = db.query(SessionModel).filter(SessionModel.session_id == session_id).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    answers = db.query(Answer).filter(Answer.session_id == session_id).all()
    
    completed_questions = []
    for answer in answers:
        question = db.query(Question).filter(Question.id == answer.question_id).first()
        if question:
            completed_questions.append({
                "question_id": question.id,
                "category": question.category,
                "title": question.title,
                "submitted_at": answer.submitted_at.isoformat(),
                "time_spent_seconds": answer.time_spent_seconds,
                "is_timeout": answer.is_timeout
            })
    
    return {
        "session_id": session_id,
        "completed_questions": completed_questions,
        "total_completed": len(completed_questions)
    }

@router.post("/{session_id}/complete")
async def complete_session(session_id: str, db: Session = Depends(get_db)):
    """Mark session as completed"""
    session = db.query(SessionModel).filter(SessionModel.session_id == session_id).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    if session.status == 'completed':
        raise HTTPException(status_code=400, detail="Session already completed")
    
    session.status = 'completed'
    db.commit()
    
    return {
        "message": "Session completed successfully",
        "session_id": session_id,
        "completed_at": datetime.utcnow().isoformat()
    }

@router.delete("/{session_id}")
async def delete_session(session_id: str, db: Session = Depends(get_db)):
    """Delete a session and all associated data"""
    session = db.query(SessionModel).filter(SessionModel.session_id == session_id).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Delete related data
    db.query(Answer).filter(Answer.session_id == session_id).delete()
    db.query(AntiCheatLog).filter(AntiCheatLog.session_id == session_id).delete()
    
    # Delete session
    db.delete(session)
    db.commit()
    
    return {"message": "Session deleted successfully"}