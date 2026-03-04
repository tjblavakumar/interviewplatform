/**
 * Timer functionality for Technical Interview Platform
 * Handles countdown timer, time tracking, and timeout detection
 */

class InterviewTimer {
    constructor() {
        this.timerElement = null;
        this.timeSpentElement = null;
        this.warningElement = null;
        this.expiredElement = null;
        this.timeRemaining = 0;
        this.timeSpent = 0;
        this.timerInterval = null;
        this.warningShown = false;
        this.expired = false;
        this.startTime = null;
        this.endTime = null;
        
        this.init();
    }
    
    init() {
        this.setupElements();
        this.loadTimerState();
        this.startTimer();
        
        // Set up visibility change detection
        document.addEventListener('visibilitychange', this.handleVisibilityChange.bind(this));
        document.addEventListener('focus', this.handleFocus.bind(this));
        document.addEventListener('blur', this.handleBlur.bind(this));
    }
    
    setupElements() {
        this.timerElement = document.getElementById('time-remaining');
        this.timeSpentElement = document.getElementById('time-spent');
        this.warningElement = document.getElementById('time-warning');
        this.expiredElement = document.getElementById('time-expired');
        
        // Get time limit from question data or default to 15 minutes
        const timeLimitElement = document.querySelector('[data-time-limit]');
        const defaultTimeLimit = 15 * 60; // 15 minutes in seconds
        
        if (timeLimitElement) {
            this.timeRemaining = parseInt(timeLimitElement.dataset.timeLimit) || defaultTimeLimit;
        } else {
            this.timeRemaining = defaultTimeLimit;
        }
        
        this.updateDisplay();
    }
    
    startTimer() {
        if (this.timerInterval) {
            clearInterval(this.timerInterval);
        }
        
        this.startTime = Date.now();
        this.warningShown = false;
        this.expired = false;
        
        this.timerInterval = setInterval(() => {
            this.tick();
        }, 1000);
        
        // Save timer state
        this.saveTimerState();
    }
    
    tick() {
        if (this.expired) return;
        
        this.timeRemaining = Math.max(0, this.timeRemaining - 1);
        this.timeSpent = Math.floor((Date.now() - this.startTime) / 1000);
        
        this.updateDisplay();
        this.checkWarnings();
        this.checkExpiration();
        
        // Save state every 5 seconds
        if (this.timeSpent % 5 === 0) {
            this.saveTimerState();
        }
    }
    
    updateDisplay() {
        if (this.timerElement) {
            this.timerElement.textContent = this.formatTime(this.timeRemaining);
        }
        
        if (this.timeSpentElement) {
            this.timeSpentElement.textContent = this.formatTime(this.timeSpent);
        }
    }
    
    checkWarnings() {
        if (!this.warningShown && this.timeRemaining <= 300) { // 5 minutes
            this.showWarning();
            this.warningShown = true;
        }
    }
    
    checkExpiration() {
        if (this.timeRemaining <= 0 && !this.expired) {
            this.handleExpiration();
        }
    }
    
    showWarning() {
        if (this.warningElement) {
            this.warningElement.style.display = 'block';
            
            // Flash warning
            let flashCount = 0;
            const flashInterval = setInterval(() => {
                this.warningElement.style.opacity = flashCount % 2 === 0 ? '1' : '0.5';
                flashCount++;
                if (flashCount > 10) {
                    clearInterval(flashInterval);
                    this.warningElement.style.opacity = '1';
                }
            }, 500);
        }
    }
    
    handleExpiration() {
        this.expired = true;
        
        if (this.timerInterval) {
            clearInterval(this.timerInterval);
        }
        
        if (this.expiredElement) {
            this.expiredElement.style.display = 'block';
        }
        
        if (this.timerElement) {
            this.timerElement.textContent = '00:00';
            this.timerElement.style.color = '#dc3545';
        }
        
        // Disable submit button
        const submitBtn = document.getElementById('submit-btn');
        if (submitBtn) {
            submitBtn.disabled = true;
            submitBtn.innerHTML = '<i class="bi bi-x-circle me-2"></i>Time Expired';
        }
        
        // Show timeout button
        const timeoutBtn = document.getElementById('timeout-btn');
        if (timeoutBtn) {
            timeoutBtn.style.display = 'block';
        }
        
        // Log timeout event
        this.logTimeoutEvent();
        
        // Save final state
        this.saveTimerState(true);
    }
    
    logTimeoutEvent() {
        // Send timeout event to server
        const sessionId = this.getSessionId();
        const questionId = this.getQuestionId();
        
        if (sessionId && questionId) {
            fetch('/api/question/timeout', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    session_id: sessionId,
                    question_id: questionId,
                    time_spent_seconds: this.timeSpent
                })
            })
            .then(response => {
                if (!response.ok) {
                    console.warn('Failed to log timeout event');
                }
            })
            .catch(error => {
                console.error('Error logging timeout event:', error);
            });
        }
    }
    
    handleVisibilityChange() {
        if (document.hidden) {
            // Tab switched away - log event
            this.logTabSwitch();
        } else {
            // Tab switched back - update time spent
            this.updateTimeSpent();
        }
    }
    
    handleFocus() {
        // Window focused - update time spent
        this.updateTimeSpent();
    }
    
    handleBlur() {
        // Window blurred - log event
        this.logTabSwitch();
    }
    
    logTabSwitch() {
        // Increment tab switch counter
        const tabSwitchesEl = document.getElementById('tab-switches');
        if (tabSwitchesEl) {
            const currentCount = parseInt(tabSwitchesEl.textContent) || 0;
            tabSwitchesEl.textContent = (currentCount + 1).toString();
        }

        // If the anti-cheat system is active, it already logs tab switches.
        if (window.antiCheatSystem) {
            return;
        }
        
        // Send event to server
        const sessionId = this.getSessionId();
        if (sessionId) {
            fetch('/api/anti-cheat/log', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    session_id: sessionId,
                    event_type: 'tab_switch',
                    details: {
                        timestamp: new Date().toISOString(),
                        time_spent: this.timeSpent,
                        remaining_time: this.timeRemaining
                    }
                })
            })
            .catch(error => {
                console.error('Error logging tab switch:', error);
            });
        }
    }
    
    updateTimeSpent() {
        // Update time spent based on actual elapsed time
        const actualTimeSpent = Math.floor((Date.now() - this.startTime) / 1000);
        const timeDifference = actualTimeSpent - this.timeSpent;
        
        if (timeDifference > 5) { // If more than 5 seconds difference
            this.timeSpent = actualTimeSpent;
            this.timeRemaining = Math.max(0, this.timeRemaining - timeDifference);
            this.updateDisplay();
            this.checkExpiration();
        }
    }
    
    formatTime(seconds) {
        const minutes = Math.floor(seconds / 60);
        const secs = seconds % 60;
        return `${minutes.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
    }
    
    saveTimerState(isExpired = false) {
        const state = {
            timeRemaining: this.timeRemaining,
            timeSpent: this.timeSpent,
            startTime: this.startTime,
            expired: isExpired,
            timestamp: Date.now()
        };
        
        const sessionId = this.getSessionId();
        const questionId = this.getQuestionId();
        
        if (sessionId && questionId) {
            localStorage.setItem(`timer_state_${sessionId}_${questionId}`, JSON.stringify(state));
        }
    }
    
    loadTimerState() {
        const sessionId = this.getSessionId();
        const questionId = this.getQuestionId();
        
        if (!sessionId || !questionId) return;
        
        const savedState = localStorage.getItem(`timer_state_${sessionId}_${questionId}`);
        
        if (savedState) {
            try {
                const state = JSON.parse(savedState);
                
                // Check if state is recent (within last hour)
                const timeSinceSave = (Date.now() - state.timestamp) / 1000;
                
                if (timeSinceSave < 3600) { // Less than 1 hour old
                    this.timeRemaining = state.timeRemaining;
                    this.timeSpent = state.timeSpent;
                    this.startTime = state.startTime;
                    this.expired = state.expired;
                    
                    if (this.expired) {
                        this.handleExpiration();
                    } else {
                        this.updateDisplay();
                        this.checkWarnings();
                    }
                    
                    console.log('Timer state restored from localStorage');
                }
            } catch (error) {
                console.error('Error loading timer state:', error);
            }
        }
    }
    
    getSessionId() {
        const urlParams = new URLSearchParams(window.location.search);
        let sessionId = urlParams.get('session_id');
        
        if (!sessionId) {
            const sessionData = localStorage.getItem('currentSession');
            if (sessionData) {
                sessionId = JSON.parse(sessionData).sessionId;
            }
        }
        
        return sessionId;
    }
    
    getQuestionId() {
        const urlParams = new URLSearchParams(window.location.search);
        let questionId = urlParams.get('question_id');
        
        if (!questionId) {
            const questionIdEl = document.getElementById('current-question-id');
            if (questionIdEl && questionIdEl.textContent !== '-') {
                questionId = questionIdEl.textContent;
            }
        }
        
        return questionId;
    }
    
    getElapsedTime() {
        return this.timeSpent;
    }
    
    getRemainingTime() {
        return this.timeRemaining;
    }
    
    isExpired() {
        return this.expired;
    }
    
    destroy() {
        if (this.timerInterval) {
            clearInterval(this.timerInterval);
            this.timerInterval = null;
        }
        
        document.removeEventListener('visibilitychange', this.handleVisibilityChange);
        document.removeEventListener('focus', this.handleFocus);
        document.removeEventListener('blur', this.handleBlur);
    }
}

// Initialize timer when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    if (document.getElementById('time-remaining') || 
        document.getElementById('time-spent')) {
        window.interviewTimer = new InterviewTimer();
    }
});

// Export for use in other scripts
if (typeof module !== 'undefined' && module.exports) {
    module.exports = InterviewTimer;
}