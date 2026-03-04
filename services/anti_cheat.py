"""
Anti-cheat service for the Technical Interview Platform
Handles detection and logging of cheating attempts
"""

from fastapi import HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
from typing import Dict, Any, Optional

from database.models import Session as SessionModel, AntiCheatLog

class AntiCheatService:
    """Service for handling anti-cheat detection and logging"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def log_event(self, session_id: str, event_type: str, details: Optional[Dict[str, Any]] = None):
        """Log an anti-cheat event"""
        # Verify session exists
        session = self.db.query(SessionModel).filter(SessionModel.session_id == session_id).first()
        
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Create anti-cheat log entry
        log_entry = AntiCheatLog(
            session_id=session_id,
            event_type=event_type,
            timestamp=datetime.utcnow(),
            details=details
        )
        
        self.db.add(log_entry)
        self.db.commit()
        
        # Update session statistics
        if event_type == 'tab_switch':
            session.total_tab_switches += 1
        elif event_type in ['copy_attempt', 'paste_attempt']:
            session.total_copy_paste_attempts += 1
        
        self.db.commit()
        
        return {
            "message": "Anti-cheat event logged",
            "session_id": session_id,
            "event_type": event_type,
            "timestamp": log_entry.timestamp.isoformat()
        }
    
    def get_session_events(self, session_id: str, limit: int = 100):
        """Get anti-cheat events for a session"""
        session = self.db.query(SessionModel).filter(SessionModel.session_id == session_id).first()
        
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        events = self.db.query(AntiCheatLog).filter(
            AntiCheatLog.session_id == session_id
        ).order_by(AntiCheatLog.timestamp.desc()).limit(limit).all()
        
        return [
            {
                "id": event.id,
                "event_type": event.event_type,
                "timestamp": event.timestamp.isoformat(),
                "details": event.details
            }
            for event in events
        ]
    
    def get_session_summary(self, session_id: str):
        """Get anti-cheat summary for a session"""
        session = self.db.query(SessionModel).filter(SessionModel.session_id == session_id).first()
        
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Get event counts by type
        events = self.db.query(AntiCheatLog).filter(
            AntiCheatLog.session_id == session_id
        ).all()
        
        event_counts = {}
        for event in events:
            event_type = event.event_type
            if event_type in event_counts:
                event_counts[event_type] += 1
            else:
                event_counts[event_type] = 1
        
        return {
            "session_id": session_id,
            "total_tab_switches": session.total_tab_switches,
            "total_copy_paste_attempts": session.total_copy_paste_attempts,
            "event_counts": event_counts,
            "total_events": len(events),
            "first_event": events[-1].timestamp.isoformat() if events else None,
            "last_event": events[0].timestamp.isoformat() if events else None
        }
    
    def validate_session_activity(self, session_id: str, time_since_last_activity: int):
        """Validate session activity and detect suspicious behavior"""
        session = self.db.query(SessionModel).filter(SessionModel.session_id == session_id).first()
        
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Check for excessive inactivity
        if time_since_last_activity > 300:  # 5 minutes
            self.log_event(
                session_id,
                'suspicious_inactivity',
                {'seconds_inactive': time_since_last_activity}
            )
        
        # Check for excessive tab switches
        if session.total_tab_switches > 10:
            self.log_event(
                session_id,
                'excessive_tab_switches',
                {'count': session.total_tab_switches}
            )
        
        # Check for excessive copy/paste attempts
        if session.total_copy_paste_attempts > 5:
            self.log_event(
                session_id,
                'excessive_copy_paste',
                {'count': session.total_copy_paste_attempts}
            )
        
        return {
            "session_id": session_id,
            "total_tab_switches": session.total_tab_switches,
            "total_copy_paste_attempts": session.total_copy_paste_attempts,
            "is_suspicious": (
                session.total_tab_switches > 10 or 
                session.total_copy_paste_attempts > 5 or
                time_since_last_activity > 300
            )
        }
    
    def get_suspicious_sessions(self, threshold_tab_switches: int = 10, threshold_copy_paste: int = 5):
        """Get list of potentially suspicious sessions"""
        sessions = self.db.query(SessionModel).filter(
            SessionModel.status == 'active'
        ).all()
        
        suspicious_sessions = []
        
        for session in sessions:
            if (session.total_tab_switches > threshold_tab_switches or 
                session.total_copy_paste_attempts > threshold_copy_paste):
                
                suspicious_sessions.append({
                    "session_id": session.session_id,
                    "candidate_name": session.candidate_name,
                    "total_tab_switches": session.total_tab_switches,
                    "total_copy_paste_attempts": session.total_copy_paste_attempts,
                    "created_at": session.created_at.isoformat(),
                    "status": session.status
                })
        
        return suspicious_sessions