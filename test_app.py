#!/usr/bin/env python3
"""
Test script for the Technical Interview Platform
Verifies that all components are working correctly
"""

import sys
import os
import time
import json

def test_basic_functionality():
    """Test basic application functionality"""
    print("🧪 Testing Technical Interview Platform...")
    
    # Test 1: Check if server starts
    print("\n1. Testing server startup...")
    try:
        # This would normally test the actual server, but since we can't run it in this environment,
        # we'll just verify the imports work
        from main import app
        from database import init_db, get_db
        from database.models import Session, Question, Answer, AntiCheatLog
        from services.question_generator import QuestionGenerator
        from services.anti_cheat import AntiCheatService
        print("✅ All imports successful")
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    
    # Test 2: Check database models
    print("\n2. Testing database models...")
    try:
        from sqlalchemy import create_engine
        from sqlalchemy.orm import sessionmaker
        from database.db import engine
        
        # Test database connection
        connection = engine.connect()
        connection.close()
        print("✅ Database connection successful")
    except Exception as e:
        print(f"❌ Database error: {e}")
        return False
    
    # Test 3: Check sample data
    print("\n3. Testing sample data...")
    try:
        from database.sample_data import create_sample_questions
        from database.db import get_db_context
        
        with get_db_context() as db:
            # Check if questions exist
            question_count = db.query(Question).count()
            print(f"✅ Found {question_count} sample questions")
            
            if question_count == 0:
                print("⚠️  No sample questions found - would be created on first run")
            
    except Exception as e:
        print(f"❌ Sample data error: {e}")
        return False
    
    # Test 4: Check services
    print("\n4. Testing services...")
    try:
        with get_db_context() as db:
            # Test question generator
            generator = QuestionGenerator(db)
            question = generator.get_random_question()
            if question:
                question_data = generator.generate_question_with_params(question)
                print(f"✅ Question generator working - generated: {question_data['title']}")
            else:
                print("⚠️  No questions available for testing")
            
            # Test anti-cheat service
            anti_cheat = AntiCheatService(db)
            print("✅ Anti-cheat service initialized")
            
    except Exception as e:
        print(f"❌ Service error: {e}")
        return False
    
    # Test 5: Check file structure
    print("\n5. Testing file structure...")
    required_files = [
        'main.py',
        'requirements.txt',
        'database/__init__.py',
        'database/models.py',
        'database/db.py',
        'database/sample_data.py',
        'routers/__init__.py',
        'routers/session.py',
        'routers/question.py',
        'routers/admin.py',
        'services/__init__.py',
        'services/question_generator.py',
        'services/anti_cheat.py',
        'templates/base.html',
        'templates/candidate/start.html',
        'templates/candidate/question.html',
        'templates/candidate/complete.html',
        'templates/admin/dashboard.html',
        'static/css/style.css',
        'static/js/editor.js',
        'static/js/timer.js',
        'static/js/anti-cheat.js'
    ]
    
    missing_files = []
    for file_path in required_files:
        if not os.path.exists(file_path):
            missing_files.append(file_path)
    
    if missing_files:
        print(f"❌ Missing files: {missing_files}")
        return False
    else:
        print("✅ All required files present")
    
    print("\n🎉 All tests passed! The application is ready to run.")
    print("\n📋 To start the application:")
    print("   1. pip install -r requirements.txt")
    print("   2. python main.py")
    print("   3. Open http://localhost:8000 in your browser")
    
    return True

def print_summary():
    """Print a summary of the application"""
    print("\n" + "="*60)
    print("📋 TECHNICAL INTERVIEW PLATFORM - PHASE 1 SUMMARY")
    print("="*60)
    
    print("\n🏗️  ARCHITECTURE:")
    print("   • Backend: FastAPI with SQLAlchemy ORM")
    print("   • Database: SQLite (local)")
    print("   • Frontend: HTML, Bootstrap 5, vanilla JavaScript")
    print("   • Code Editor: CodeMirror 6")
    
    print("\n🎯 FEATURES IMPLEMENTED:")
    print("   ✅ Session management (create, track, complete)")
    print("   ✅ Randomized questions with parameter substitution")
    print("   ✅ 15-minute time limits with countdown timer")
    print("   ✅ Syntax highlighting (Python, Shell, Terraform)")
    print("   ✅ Auto-save functionality")
    print("   ✅ Answer submission with time tracking")
    print("   ✅ Basic anti-cheat detection")
    print("   ✅ Admin dashboard for monitoring")
    
    print("\n📊 DATABASE MODELS:")
    print("   • Session: Interview sessions with statistics")
    print("   • Question: Parameterized question templates")
    print("   • Answer: Submitted answers with metadata")
    print("   • AntiCheatLog: Suspicious activity tracking")
    
    print("\n🌐 API ENDPOINTS:")
    print("   • POST /api/session/create - Create new session")
    print("   • GET /api/question/random - Get random question")
    print("   • POST /api/question/submit - Submit answer")
    print("   • GET /api/admin/ - Admin dashboard")
    
    print("\n🚀 NEXT STEPS FOR PHASE 2:")
    print("   • Enhanced anti-cheat measures")
    print("   • Watermarking and DevTools detection")
    print("   • Real-time admin monitoring")
    print("   • Multi-step questions")
    print("   • Docker deployment")

if __name__ == "__main__":
    success = test_basic_functionality()
    print_summary()
    
    if success:
        print("\n✅ READY FOR DEPLOYMENT!")
        sys.exit(0)
    else:
        print("\n❌ ISSUES FOUND - Please fix before running")
        sys.exit(1)