"""
Question management router for the Technical Interview Platform
Handles question retrieval, answer submission, and question flow
"""

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import json
from typing import Optional
from pydantic import BaseModel

from database import get_db
from database.models import Session as SessionModel, Question, Answer, AntiCheatLog
from services.question_generator import QuestionGenerator
from services.anti_cheat import AntiCheatService

router = APIRouter()
answer_router = APIRouter()


class SubmitAnswerRequest(BaseModel):
    session_id: str
    question_id: int
    code_submitted: str
    time_spent_seconds: int
    tab_switches: int = 0
    copy_paste_attempts: int = 0
    is_timeout: bool = False


class TimeoutRequest(BaseModel):
    session_id: str
    question_id: int
    time_spent_seconds: int

@router.get("/random")
async def get_random_question(
    session_id: str,
    category: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get a random question for a session"""
    # Verify session exists
    session = db.query(SessionModel).filter(SessionModel.session_id == session_id).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    if session.status != 'active':
        raise HTTPException(status_code=400, detail="Session is not active")
    
    # Get question generator
    generator = QuestionGenerator(db)
    
    # Get random question
    question = generator.get_random_question(category)
    
    if not question:
        raise HTTPException(status_code=404, detail="No questions available")
    
    # Generate question with parameters
    question_data = generator.generate_question_with_params(question)
    
    # Update session with current question
    session.current_question_id = question.id
    db.commit()
    
    return {
        "session_id": session_id,
        "question": question_data,
        "generated_at": datetime.utcnow().isoformat()
    }

@router.get("/{question_id}")
async def get_question_by_id(
    question_id: int,
    session_id: str,
    db: Session = Depends(get_db)
):
    """Get a specific question by ID"""
    # Verify session exists
    session = db.query(SessionModel).filter(SessionModel.session_id == session_id).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Get question
    question = db.query(Question).filter(Question.id == question_id).first()
    
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")
    
    if not question.is_active:
        raise HTTPException(status_code=400, detail="Question is not active")
    
    # Get question generator
    generator = QuestionGenerator(db)
    
    # Generate question with parameters
    question_data = generator.generate_question_with_params(question)
    
    return {
        "session_id": session_id,
        "question": question_data,
        "generated_at": datetime.utcnow().isoformat()
    }

@router.post("/submit")
async def submit_answer(
    payload: SubmitAnswerRequest,
    db: Session = Depends(get_db)
):
    """Submit an answer for a question"""
    session_id = payload.session_id
    question_id = payload.question_id
    code_submitted = payload.code_submitted
    time_spent_seconds = payload.time_spent_seconds
    tab_switches = payload.tab_switches
    copy_paste_attempts = payload.copy_paste_attempts
    is_timeout = payload.is_timeout

    # Verify session exists
    session = db.query(SessionModel).filter(SessionModel.session_id == session_id).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    if session.status != 'active':
        raise HTTPException(status_code=400, detail="Session is not active")
    
    # Verify question exists
    question = db.query(Question).filter(Question.id == question_id).first()
    
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")
    
    # Create answer record
    answer = Answer(
        session_id=session_id,
        question_id=question_id,
        code_submitted=code_submitted,
        submitted_at=datetime.utcnow(),
        time_spent_seconds=time_spent_seconds,
        tab_switches=tab_switches,
        copy_paste_attempts=copy_paste_attempts,
        is_timeout=is_timeout
    )
    
    db.add(answer)
    db.commit()
    db.refresh(answer)
    
    # Update session statistics
    session.total_tab_switches += tab_switches
    session.total_copy_paste_attempts += copy_paste_attempts
    session.current_question_id = None  # Clear current question
    db.commit()
    
    # Log anti-cheat events if any
    if tab_switches > 0:
        anti_cheat_log = AntiCheatLog(
            session_id=session_id,
            event_type='tab_switch',
            details={'count': tab_switches, 'question_id': question_id}
        )
        db.add(anti_cheat_log)
    
    if copy_paste_attempts > 0:
        anti_cheat_log = AntiCheatLog(
            session_id=session_id,
            event_type='copy_attempt',
            details={'count': copy_paste_attempts, 'question_id': question_id}
        )
        db.add(anti_cheat_log)
    
    db.commit()
    
    return {
        "message": "Answer submitted successfully",
        "answer_id": answer.id,
        "submitted_at": answer.submitted_at.isoformat(),
        "time_spent_seconds": time_spent_seconds,
        "tab_switches": tab_switches,
        "copy_paste_attempts": copy_paste_attempts,
        "is_timeout": is_timeout
    }


@answer_router.post("/submit")
async def submit_answer_alias(
    payload: SubmitAnswerRequest,
    db: Session = Depends(get_db)
):
    """Alias endpoint for compatibility with /api/answer/submit"""
    return await submit_answer(payload, db)

@router.get("/{session_id}/current")
async def get_current_question(
    session_id: str,
    db: Session = Depends(get_db)
):
    """Get the current question for a session"""
    session = db.query(SessionModel).filter(SessionModel.session_id == session_id).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    if not session.current_question_id:
        raise HTTPException(status_code=404, detail="No current question")
    
    question = db.query(Question).filter(Question.id == session.current_question_id).first()
    
    if not question:
        raise HTTPException(status_code=404, detail="Current question not found")
    
    # Get question generator
    generator = QuestionGenerator(db)
    
    # Generate question with parameters
    question_data = generator.generate_question_with_params(question)
    
    return {
        "session_id": session_id,
        "question": question_data,
        "current_question_id": session.current_question_id
    }

@router.post("/timeout")
async def handle_timeout(
    payload: TimeoutRequest,
    db: Session = Depends(get_db)
):
    """Handle question timeout"""
    session_id = payload.session_id
    question_id = payload.question_id
    time_spent_seconds = payload.time_spent_seconds

    # Verify session exists
    session = db.query(SessionModel).filter(SessionModel.session_id == session_id).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    if session.status != 'active':
        raise HTTPException(status_code=400, detail="Session is not active")
    
    # Create timeout answer record
    answer = Answer(
        session_id=session_id,
        question_id=question_id,
        code_submitted="",  # No code submitted due to timeout
        submitted_at=datetime.utcnow(),
        time_spent_seconds=time_spent_seconds,
        tab_switches=0,
        copy_paste_attempts=0,
        is_timeout=True
    )
    
    db.add(answer)
    db.commit()
    
    # Update session
    session.current_question_id = None
    db.commit()
    
    # Log timeout event
    anti_cheat_log = AntiCheatLog(
        session_id=session_id,
        event_type='timeout',
        details={'question_id': question_id, 'time_spent': time_spent_seconds}
    )
    db.add(anti_cheat_log)
    db.commit()
    
    return {
        "message": "Timeout handled successfully",
        "answer_id": answer.id,
        "is_timeout": True
    }


@router.post("/{session_id}/timeout")
async def handle_timeout_legacy(
    session_id: str,
    question_id: int,
    time_spent_seconds: int,
    db: Session = Depends(get_db)
):
    """Legacy timeout endpoint retained for compatibility"""
    payload = TimeoutRequest(
        session_id=session_id,
        question_id=question_id,
        time_spent_seconds=time_spent_seconds
    )
    return await handle_timeout(payload, db)

@router.get("/{session_id}/stats")
async def get_session_stats(
    session_id: str,
    db: Session = Depends(get_db)
):
    """Get session statistics"""
    session = db.query(SessionModel).filter(SessionModel.session_id == session_id).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Get answer statistics
    answers = db.query(Answer).filter(Answer.session_id == session_id).all()
    
    total_questions = len(answers)
    total_time_spent = sum(a.time_spent_seconds for a in answers)
    total_tab_switches = sum(a.tab_switches for a in answers)
    total_copy_paste_attempts = sum(a.copy_paste_attempts for a in answers)
    timeout_count = sum(1 for a in answers if a.is_timeout)
    
    # Get anti-cheat statistics
    anti_cheat_logs = db.query(AntiCheatLog).filter(AntiCheatLog.session_id == session_id).all()
    
    return {
        "session_id": session_id,
        "candidate_name": session.candidate_name,
        "status": session.status,
        "created_at": session.created_at.isoformat(),
        "total_questions": total_questions,
        "total_time_spent_seconds": total_time_spent,
        "average_time_per_question": total_time_spent / total_questions if total_questions > 0 else 0,
        "total_tab_switches": total_tab_switches,
        "total_copy_paste_attempts": total_copy_paste_attempts,
        "timeout_count": timeout_count,
        "anti_cheat_events": len(anti_cheat_logs),
        "current_question_id": session.current_question_id
    }