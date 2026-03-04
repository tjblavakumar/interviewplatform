from sqlalchemy import create_engine, Column, Integer, String, DateTime, JSON, Boolean, Text, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker
from datetime import datetime

Base = declarative_base()

class Session(Base):
    __tablename__ = 'sessions'
    
    id = Column(Integer, primary_key=True)
    session_id = Column(String(8), unique=True, nullable=False, index=True)
    candidate_name = Column(String(100), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    status = Column(String(20), default='active')  # active, completed, abandoned
    current_question_id = Column(Integer, nullable=True)
    total_tab_switches = Column(Integer, default=0)
    total_copy_paste_attempts = Column(Integer, default=0)
    
    # Relationships
    answers = relationship("Answer", back_populates="session")
    anti_cheat_logs = relationship("AntiCheatLog", back_populates="session")

class Question(Base):
    __tablename__ = 'questions'
    
    id = Column(Integer, primary_key=True)
    category = Column(String(20), nullable=False)  # python, shell, terraform
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    template = Column(Text, nullable=False)  # Question template with {placeholders}
    time_limit_minutes = Column(Integer, default=15)
    parameters_schema = Column(JSON, nullable=False)  # Defines what to randomize
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    difficulty = Column(String(10), default='medium')  # easy, medium, hard
    
    # Relationships
    answers = relationship("Answer", back_populates="question")

class Answer(Base):
    __tablename__ = 'answers'
    
    id = Column(Integer, primary_key=True)
    session_id = Column(String(8), ForeignKey('sessions.session_id'), index=True)
    question_id = Column(Integer, ForeignKey('questions.id'))
    code_submitted = Column(Text)
    submitted_at = Column(DateTime, default=datetime.utcnow)
    time_spent_seconds = Column(Integer)
    tab_switches = Column(Integer, default=0)
    copy_paste_attempts = Column(Integer, default=0)
    is_timeout = Column(Boolean, default=False)
    
    # Relationships
    session = relationship("Session", back_populates="answers")
    question = relationship("Question", back_populates="answers")

class AntiCheatLog(Base):
    __tablename__ = 'anti_cheat_logs'
    
    id = Column(Integer, primary_key=True)
    session_id = Column(String(8), ForeignKey('sessions.session_id'), index=True)
    event_type = Column(String(20))  # tab_switch, copy_attempt, paste_attempt, fullscreen_exit
    timestamp = Column(DateTime, default=datetime.utcnow)
    details = Column(JSON, nullable=True)
    
    # Relationships
    session = relationship("Session", back_populates="anti_cheat_logs")