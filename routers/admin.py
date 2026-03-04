"""
Admin dashboard router for the Technical Interview Platform
Handles admin views and session monitoring
"""

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime, timedelta

from database import get_db
from database.models import Session as SessionModel, Question, Answer, AntiCheatLog
from services.anti_cheat import AntiCheatService

router = APIRouter()

@router.get("/")
async def admin_overview(db: Session = Depends(get_db)):
    """Admin overview summary"""
    # Get session statistics
    total_sessions = db.query(SessionModel).count()
    active_sessions = db.query(SessionModel).filter(SessionModel.status == 'active').count()
    completed_sessions = db.query(SessionModel).filter(SessionModel.status == 'completed').count()
    
    # Get recent sessions
    recent_sessions = db.query(SessionModel).order_by(SessionModel.created_at.desc()).limit(10).all()
    
    # Get question statistics
    total_questions = db.query(Question).filter(Question.is_active == True).count()
    questions_by_category = {}
    for category in ['python', 'shell', 'terraform']:
        count = db.query(Question).filter(
            Question.category == category,
            Question.is_active == True
        ).count()
        questions_by_category[category] = count
    
    # Get recent answers
    recent_answers = db.query(Answer).order_by(Answer.submitted_at.desc()).limit(10).all()
    
    return {
        "sessions": {
            "total": total_sessions,
            "active": active_sessions,
            "completed": completed_sessions,
            "recent": [
                {
                    "session_id": session.session_id,
                    "candidate_name": session.candidate_name,
                    "status": session.status,
                    "created_at": session.created_at.isoformat()
                }
                for session in recent_sessions
            ]
        },
        "questions": {
            "total": total_questions,
            "by_category": questions_by_category
        },
        "answers": {
            "recent": [
                {
                    "id": answer.id,
                    "session_id": answer.session_id,
                    "question_id": answer.question_id,
                    "submitted_at": answer.submitted_at.isoformat(),
                    "is_timeout": answer.is_timeout
                }
                for answer in recent_answers
            ]
        }
    }

@router.get("/sessions")
async def get_all_sessions(
    status: Optional[str] = None,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """Get all sessions with optional filtering"""
    query = db.query(SessionModel)
    
    if status:
        query = query.filter(SessionModel.status == status)
    
    sessions = query.order_by(SessionModel.created_at.desc()).limit(limit).all()
    
    return [
        {
            "session_id": session.session_id,
            "candidate_name": session.candidate_name,
            "status": session.status,
            "created_at": session.created_at.isoformat(),
            "total_tab_switches": session.total_tab_switches,
            "total_copy_paste_attempts": session.total_copy_paste_attempts,
            "current_question_id": session.current_question_id
        }
        for session in sessions
    ]

@router.get("/sessions/{session_id}")
async def get_session_details(
    session_id: str,
    db: Session = Depends(get_db)
):
    """Get detailed information about a specific session"""
    session = db.query(SessionModel).filter(SessionModel.session_id == session_id).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Get answers for this session
    answers = db.query(Answer).filter(Answer.session_id == session_id).all()
    
    # Get anti-cheat logs
    anti_cheat_service = AntiCheatService(db)
    anti_cheat_summary = anti_cheat_service.get_session_summary(session_id)
    
    # Get current question if exists
    current_question = None
    if session.current_question_id:
        question = db.query(Question).filter(Question.id == session.current_question_id).first()
        if question:
            current_question = {
                "id": question.id,
                "category": question.category,
                "title": question.title,
                "description": question.description
            }
    
    return {
        "session": {
            "session_id": session.session_id,
            "candidate_name": session.candidate_name,
            "status": session.status,
            "created_at": session.created_at.isoformat(),
            "total_tab_switches": session.total_tab_switches,
            "total_copy_paste_attempts": session.total_copy_paste_attempts,
            "current_question": current_question
        },
        "answers": [
            {
                "id": answer.id,
                "question_id": answer.question_id,
                "submitted_at": answer.submitted_at.isoformat(),
                "time_spent_seconds": answer.time_spent_seconds,
                "tab_switches": answer.tab_switches,
                "copy_paste_attempts": answer.copy_paste_attempts,
                "is_timeout": answer.is_timeout
            }
            for answer in answers
        ],
        "anti_cheat": anti_cheat_summary
    }

@router.get("/questions")
async def get_all_questions(
    category: Optional[str] = None,
    status: Optional[str] = None,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get all questions with optional filtering"""
    query = db.query(Question)
    
    if category:
        query = query.filter(Question.category == category)
    
    if status == 'active':
        query = query.filter(Question.is_active == True)
    elif status == 'inactive':
        query = query.filter(Question.is_active == False)
    
    questions = query.order_by(Question.created_at.desc()).limit(limit).all()
    
    return [
        {
            "id": question.id,
            "category": question.category,
            "title": question.title,
            "description": question.description,
            "time_limit_minutes": question.time_limit_minutes,
            "difficulty": question.difficulty,
            "is_active": question.is_active,
            "created_at": question.created_at.isoformat()
        }
        for question in questions
    ]

@router.get("/statistics")
async def get_platform_statistics(db: Session = Depends(get_db)):
    """Get platform-wide statistics"""
    # Session statistics
    total_sessions = db.query(SessionModel).count()
    active_sessions = db.query(SessionModel).filter(SessionModel.status == 'active').count()
    completed_sessions = db.query(SessionModel).filter(SessionModel.status == 'completed').count()
    
    # Question statistics
    total_questions = db.query(Question).count()
    active_questions = db.query(Question).filter(Question.is_active == True).count()
    
    questions_by_category = {}
    for category in ['python', 'shell', 'terraform']:
        count = db.query(Question).filter(
            Question.category == category,
            Question.is_active == True
        ).count()
        questions_by_category[category] = count
    
    # Answer statistics
    total_answers = db.query(Answer).count()
    timeout_answers = db.query(Answer).filter(Answer.is_timeout == True).count()
    
    # Anti-cheat statistics
    total_anti_cheat_events = db.query(AntiCheatLog).count()
    
    # Recent activity (last 24 hours)
    yesterday = datetime.utcnow() - timedelta(hours=24)
    recent_sessions = db.query(SessionModel).filter(
        SessionModel.created_at >= yesterday
    ).count()
    
    recent_answers = db.query(Answer).filter(
        Answer.submitted_at >= yesterday
    ).count()
    
    return {
        "sessions": {
            "total": total_sessions,
            "active": active_sessions,
            "completed": completed_sessions
        },
        "questions": {
            "total": total_questions,
            "active": active_questions,
            "by_category": questions_by_category
        },
        "answers": {
            "total": total_answers,
            "timeouts": timeout_answers,
            "timeout_rate": (timeout_answers / total_answers * 100) if total_answers > 0 else 0
        },
        "anti_cheat": {
            "total_events": total_anti_cheat_events
        },
        "recent_activity": {
            "recent_sessions_24h": recent_sessions,
            "recent_answers_24h": recent_answers
        }
    }

@router.get("/suspicious")
async def get_suspicious_activity(
    threshold_tab_switches: int = 10,
    threshold_copy_paste: int = 5,
    db: Session = Depends(get_db)
):
    """Get potentially suspicious sessions"""
    anti_cheat_service = AntiCheatService(db)
    suspicious_sessions = anti_cheat_service.get_suspicious_sessions(
        threshold_tab_switches, 
        threshold_copy_paste
    )
    
    return {
        "suspicious_sessions": suspicious_sessions,
        "thresholds": {
            "tab_switches": threshold_tab_switches,
            "copy_paste": threshold_copy_paste
        },
        "total_suspicious": len(suspicious_sessions)
    }

@router.delete("/sessions/{session_id}/clear")
async def clear_session_data(
    session_id: str,
    db: Session = Depends(get_db)
):
    """Clear all data for a specific session (for testing/admin purposes)"""
    session = db.query(SessionModel).filter(SessionModel.session_id == session_id).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Delete related data
    db.query(Answer).filter(Answer.session_id == session_id).delete()
    db.query(AntiCheatLog).filter(AntiCheatLog.session_id == session_id).delete()
    
    # Delete session
    db.delete(session)
    db.commit()
    
    return {"message": f"Session {session_id} and all related data cleared successfully"}