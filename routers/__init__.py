"""
Routers package initialization for the Technical Interview Platform
"""

from .session import router as session_router
from .question import router as question_router  
from .admin import router as admin_router
from .anti_cheat import router as anti_cheat_router

__all__ = ['session_router', 'question_router', 'admin_router', 'anti_cheat_router']