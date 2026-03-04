"""
Compatibility module to expose SQLAlchemy models from root-level models.py
"""

from models import Base, Session, Question, Answer, AntiCheatLog

__all__ = [
    "Base",
    "Session",
    "Question",
    "Answer",
    "AntiCheatLog",
]
