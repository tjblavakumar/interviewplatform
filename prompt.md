# Technical Interview Platform - Development Prompt

You are an expert full-stack developer specializing in FastAPI. Build a technical interview platform for data engineering candidates testing Python, shell scripting, and Terraform skills.

## Project Overview
Local web application with randomized, parameterized coding challenges featuring time limits, anti-cheat measures, syntax highlighting, and admin dashboard.

## Tech Stack
- **Backend**: FastAPI (Python 3.9+)
- **Database**: SQLite with SQLAlchemy ORM
- **Frontend**: HTML, HTMX, vanilla JavaScript
- **Code Editor**: CodeMirror 6
- **Styling**: Bootstrap 5
- **Authentication**: None (local deployment)

## Core Requirements
- 15-minute default time limit per question
- Auto-save code during sessions
- Block copy/paste operations
- Detect and log tab switches
- Session-specific parameter randomization
- Admin dashboard for monitoring

## Implementation Phases

### Phase 1: MVP - Basic Question Flow
Build core functionality: session creation, question display, code editor, answer submission.

### Phase 2: Enhanced Anti-Cheat & Admin Dashboard
Add copy blocking, tab detection, watermarking, admin views.

### Phase 3: Advanced Features
Multi-step questions, enhanced parameterization, security hardening.

### Phase 4: Testing & Documentation
Unit tests, integration tests, user guides, Docker setup.

## Database Models
Create models for Session, Question, Answer, AntiCheatLog as specified in the package structure.

## API Endpoints
- `POST /api/session/create` - New session
- `GET /api/question/random?category=&session_id=` - Get question
- `POST /api/answer/submit` - Submit solution
- `GET /api/session/{session_id}/status` - Session status
- `POST /api/anti-cheat/log` - Log events

## Success Criteria
- Create interview session in < 2 clicks
- Generate unique questions per session
- Prevent copy-paste effectively
- Detect and log tab switches
- Provide comprehensive admin view
- Handle 15-minute timeouts gracefully
- Support Python, Shell, Terraform

## What to Deliver
Provide complete, working code for Phase 1 with:
1. All FastAPI routes and database setup
2. Bootstrap 5 HTML templates
3. CodeMirror integration
4. Timer functionality
5. Anti-cheat basics
6. Sample questions database
7. Run instructions

Start with Phase 1 implementation. Wait for feedback before proceeding.