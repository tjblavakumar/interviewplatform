# Technical Interview Platform - Phase 1 MVP

A local web application for technical interviews testing Python, shell scripting, and Terraform skills with randomized questions, time limits, and anti-cheat measures.

## Features

### Phase 1 MVP - Basic Question Flow
- ✅ Session creation and management
- ✅ Randomized, parameterized questions
- ✅ 15-minute default time limit per question
- ✅ Auto-save code during sessions
- ✅ Syntax highlighting for Python, Shell, and Terraform
- ✅ Answer submission with time tracking
- ✅ Admin dashboard for monitoring
- ✅ Basic anti-cheat detection (tab switches, copy/paste)

### Upcoming Features (Phase 2+)
- Enhanced anti-cheat measures
- Watermarking and DevTools detection
- Multi-step questions
- Advanced parameterization
- Docker deployment

## Tech Stack

- **Backend**: FastAPI (Python 3.9+)
- **Database**: SQLite with SQLAlchemy ORM
- **Frontend**: HTML, HTMX, vanilla JavaScript
- **Code Editor**: CodeMirror 6
- **Styling**: Bootstrap 5
- **Authentication**: None (local deployment)

## Installation

### Prerequisites
- Python 3.9+
- pip

### Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd interview-platform
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   python main.py
   ```

4. **Access the application**
   - Open your browser and navigate to `http://localhost:8000`
   - For admin dashboard: `http://localhost:8000/admin`

## Project Structure

```
interview-platform/
├── main.py                    # FastAPI app entry point
├── requirements.txt           # Python dependencies
├── README.md                 # This file
├── database/
│   ├── __init__.py           # Database package initialization
│   ├── models.py             # SQLAlchemy models
│   ├── db.py                 # Database connection and utilities
│   └── sample_data.py        # Sample questions and data
├── routers/
│   ├── __init__.py           # Routers package initialization
│   ├── session.py            # Session management endpoints
│   ├── question.py           # Question and answer endpoints
│   └── admin.py              # Admin dashboard endpoints
├── services/
│   ├── __init__.py           # Services package initialization
│   ├── question_generator.py # Question parameterization service
│   └── anti_cheat.py         # Anti-cheat detection service
├── static/
│   ├── css/
│   │   └── style.css         # Custom CSS styles
│   ├── js/
│   │   ├── editor.js         # CodeMirror integration
│   │   ├── timer.js          # Timer functionality
│   │   └── anti-cheat.js     # Anti-cheat detection
│   └── lib/
│       └── codemirror.min.js # CodeMirror library (CDN)
└── templates/
    ├── base.html             # Base template with Bootstrap
    ├── candidate/
    │   ├── start.html        # Session creation page
    │   ├── question.html     # Question display with editor
    │   └── complete.html     # Completion confirmation
    └── admin/
        ├── dashboard.html    # Admin overview
        └── session_detail.html # Session details view
```

## API Endpoints

### Session Management
- `POST /api/session/create` - Create new interview session
- `GET /api/session/{session_id}/status` - Get session status
- `GET /api/session/{session_id}/questions/completed` - Get completed questions
- `POST /api/session/{session_id}/complete` - Mark session as completed
- `DELETE /api/session/{session_id}` - Delete session and data

### Question Management
- `GET /api/question/random?session_id=&category=` - Get random question
- `GET /api/question/{question_id}?session_id=` - Get specific question
- `POST /api/question/submit` - Submit answer
- `POST /api/answer/submit` - Submit answer (alias)
- `POST /api/question/timeout` - Handle question timeout
- `GET /api/session/{session_id}/current` - Get current question
- `GET /api/session/{session_id}/stats` - Get session statistics

### Admin Dashboard
- `GET /api/admin/` - Admin overview summary (JSON)
- `GET /api/admin/sessions` - Get all sessions
- `GET /api/admin/sessions/{session_id}` - Get session details
- `GET /api/admin/questions` - Get all questions
- `GET /api/admin/statistics` - Get platform statistics
- `GET /api/admin/suspicious` - Get suspicious sessions
- `DELETE /api/admin/sessions/{session_id}/clear` - Clear session data

### Anti-Cheat
- `POST /api/anti-cheat/log` - Log anti-cheat events

## Database Models

### Session
- `id`: Primary key
- `session_id`: Unique 8-character session identifier
- `candidate_name`: Candidate's name
- `created_at`: Session creation timestamp
- `status`: active, completed, abandoned
- `current_question_id`: Currently active question
- `total_tab_switches`: Count of tab switches
- `total_copy_paste_attempts`: Count of copy/paste attempts

### Question
- `id`: Primary key
- `category`: python, shell, terraform
- `title`: Question title
- `description`: Question description
- `template`: Question template with {placeholders}
- `time_limit_minutes`: Time limit for question
- `parameters_schema`: JSON schema for parameter randomization
- `is_active`: Whether question is active
- `difficulty`: easy, medium, hard

### Answer
- `id`: Primary key
- `session_id`: Foreign key to session
- `question_id`: Foreign key to question
- `code_submitted`: Candidate's code submission
- `submitted_at`: Submission timestamp
- `time_spent_seconds`: Time spent on question
- `tab_switches`: Tab switches during question
- `copy_paste_attempts`: Copy/paste attempts
- `is_timeout`: Whether question timed out

### AntiCheatLog
- `id`: Primary key
- `session_id`: Foreign key to session
- `event_type`: tab_switch, copy_attempt, paste_attempt, etc.
- `timestamp`: Event timestamp
- `details`: Additional event details (JSON)

## Usage

### Starting an Interview
1. Navigate to `http://localhost:8000`
2. Enter candidate name and optional category preference
3. Click "Start Interview"
4. Session ID will be displayed - keep this for reference
5. Click "Continue to Question" to begin

### During the Interview
- **Timer**: 15-minute countdown with 5-minute warning
- **Editor**: Syntax highlighting for selected language
- **Auto-save**: Code automatically saved every 30 seconds
- **Anti-cheat**: Tab switches and copy/paste operations logged
- **Submission**: Click "Submit Answer" when ready

### Admin Dashboard
1. Navigate to `http://localhost:8000/admin`
2. View platform statistics and active sessions
3. Monitor suspicious activity
4. View detailed session information
5. Clear session data if needed

## Anti-Cheat Features

### Current (Phase 1)
- Tab switch detection via visibility API
- Copy/paste operation logging
- Context menu prevention
- Keyboard shortcut monitoring
- Activity tracking

### Planned (Phase 2)
- DevTools detection
- Watermarking
- Screenshot prevention
- Enhanced activity monitoring
- Suspicious behavior analysis

## Development

### Adding New Questions
1. Edit `database/sample_data.py`
2. Add new question to appropriate category
3. Define parameter schema for randomization
4. Restart application to load new questions

### Customizing Time Limits
- Default: 15 minutes per question
- Can be customized per question in database
- Timer warnings at 5 minutes remaining

### Extending Anti-Cheat
- Modify `static/js/anti-cheat.js`
- Add new event listeners
- Update server-side logging in `services/anti_cheat.py`

## Troubleshooting

### Common Issues
1. **Port already in use**: Change port in `main.py` or kill existing process
2. **Database errors**: Delete `interview.db` and restart to recreate
3. **Missing dependencies**: Run `pip install -r requirements.txt`
4. **CORS issues**: Check CORS middleware configuration

### Logs
- Application logs to console with INFO level
- Database operations logged automatically
- Anti-cheat events logged to database

## Security Notes

- **Local deployment only**: No authentication implemented
- **No sensitive data**: Questions and answers are non-sensitive
- **Anti-cheat monitoring**: All suspicious activity logged
- **Session isolation**: Each session has unique ID

## License

This project is for educational purposes. See LICENSE file for details.

## Contributing

1. Fork the repository
2. Create feature branch
3. Make changes with tests
4. Submit pull request

## Future Enhancements

### Phase 2
- [ ] Enhanced anti-cheat measures
- [ ] Watermarking and DevTools detection
- [ ] Admin session monitoring
- [ ] Real-time activity dashboard

### Phase 3
- [ ] Multi-step questions
- [ ] Advanced parameterization
- [ ] Code execution and validation
- [ ] Performance metrics

### Phase 4
- [ ] Docker deployment
- [ ] Unit and integration tests
- [ ] User documentation
- [ ] API documentation