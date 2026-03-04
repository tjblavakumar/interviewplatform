/**
 * CodeMirror Editor Integration for Technical Interview Platform
 * Handles syntax highlighting, language switching, and editor functionality
 */

class InterviewEditor {
    constructor() {
        this.editor = null;
        this.currentLanguage = 'python';
        this.sessionId = null;
        this.questionId = null;
        this.autoSaveTimer = null;
        
        this.init();
    }
    
    init() {
        // Initialize CodeMirror editor
        this.initializeEditor();
        
        // Set up event listeners
        this.setupEventListeners();
        
        // Load saved code if exists
        this.loadSavedCode();
        
        // Start auto-save
        this.startAutoSave();
    }
    
    initializeEditor() {
        const editorElement = document.getElementById('code-editor');
        
        if (!editorElement) {
            console.warn('Code editor element not found');
            return;
        }
        
        // Initialize CodeMirror
        this.editor = CodeMirror.fromTextArea(editorElement, {
            lineNumbers: true,
            lineWrapping: true,
            theme: 'dracula',
            mode: 'python',
            indentUnit: 4,
            smartIndent: true,
            tabSize: 4,
            indentWithTabs: false,
            extraKeys: {
                'Tab': this.handleTab.bind(this),
                'Shift-Tab': this.handleShiftTab.bind(this),
                'Ctrl-S': this.handleSave.bind(this),
                'Cmd-S': this.handleSave.bind(this)
            },
            gutters: ['CodeMirror-linenumbers', 'breakpoints'],
            styleActiveLine: true,
            matchBrackets: true,
            autoCloseBrackets: true,
            highlightSelectionMatches: true
        });
        
        // Set up editor events
        this.editor.on('change', this.handleEditorChange.bind(this));
        this.editor.on('focus', this.handleEditorFocus.bind(this));
        this.editor.on('blur', this.handleEditorBlur.bind(this));
        
        // Apply custom styling
        this.applyCustomStyling();
    }
    
    setupEventListeners() {
        // Language selector
        const languageSelect = document.getElementById('language-select');
        if (languageSelect) {
            languageSelect.addEventListener('change', (e) => {
                this.switchLanguage(e.target.value);
            });
        }
        
        // Save button
        const saveBtn = document.getElementById('save-btn');
        if (saveBtn) {
            saveBtn.addEventListener('click', this.handleSave.bind(this));
        }
        
        // Clear button
        const clearBtn = document.getElementById('clear-btn');
        if (clearBtn) {
            clearBtn.addEventListener('click', this.handleClear.bind(this));
        }
        
        // Submit button
        const submitBtn = document.getElementById('submit-btn');
        if (submitBtn) {
            submitBtn.addEventListener('click', this.handleSubmit.bind(this));
        }
        
        // Timeout button
        const timeoutBtn = document.getElementById('timeout-btn');
        if (timeoutBtn) {
            timeoutBtn.addEventListener('click', this.handleTimeout.bind(this));
        }
        
        // Keyboard shortcuts
        document.addEventListener('keydown', this.handleKeyboardShortcuts.bind(this));
    }
    
    switchLanguage(language) {
        this.currentLanguage = language;
        
        // Update CodeMirror mode
        switch (language) {
            case 'python':
                this.editor.setOption('mode', 'python');
                this.editor.setOption('indentUnit', 4);
                break;
            case 'shell':
                this.editor.setOption('mode', 'shell');
                this.editor.setOption('indentUnit', 2);
                break;
            case 'terraform':
                this.editor.setOption('mode', 'terraform');
                this.editor.setOption('indentUnit', 2);
                break;
            default:
                this.editor.setOption('mode', 'text');
        }
        
        // Update editor theme based on language
        this.updateThemeForLanguage(language);
        
        // Save current state
        this.saveEditorState();
    }
    
    updateThemeForLanguage(language) {
        const themes = {
            'python': 'dracula',
            'shell': 'material',
            'terraform': 'monokai'
        };
        
        const theme = themes[language] || 'default';
        this.editor.setOption('theme', theme);
    }
    
    handleEditorChange(editor, change) {
        // Enable submit button when there's content
        const submitBtn = document.getElementById('submit-btn');
        if (submitBtn) {
            submitBtn.disabled = this.editor.getValue().trim().length === 0;
        }
        
        // Update character count
        this.updateCharacterCount();
        
        // Save to localStorage
        this.saveToLocalStorage();
    }
    
    handleEditorFocus() {
        // Add focus indicator
        const container = document.getElementById('editor-container');
        if (container) {
            container.classList.add('focus');
        }
    }
    
    handleEditorBlur() {
        // Remove focus indicator
        const container = document.getElementById('editor-container');
        if (container) {
            container.classList.remove('focus');
        }
    }
    
    handleTab(cm, change) {
        // Handle tab insertion
        const spaces = Array(cm.getOption('indentUnit') + 1).join(' ');
        cm.replaceSelection(spaces);
    }
    
    handleShiftTab(cm, change) {
        // Handle shift-tab (unindent)
        const cursor = cm.getCursor();
        const line = cm.getLine(cursor.line);
        const indentUnit = cm.getOption('indentUnit');
        
        if (line.slice(0, indentUnit) === ' '.repeat(indentUnit)) {
            cm.replaceRange('', {line: cursor.line, ch: 0}, {line: cursor.line, ch: indentUnit});
        }
    }
    
    handleSave(e) {
        e.preventDefault();
        this.saveEditorState();
        this.showSaveNotification();
    }
    
    handleClear() {
        if (confirm('Are you sure you want to clear your code? This action cannot be undone.')) {
            this.editor.setValue('');
            this.saveToLocalStorage();
            this.saveEditorState();
        }
    }
    
    handleSubmit() {
        const code = this.editor.getValue();
        const timeSpent = this.getTimeSpent();
        const tabSwitches = this.getTabSwitches();
        const copyPasteAttempts = this.getCopyPasteAttempts();
        
        // Submit answer
        this.submitAnswer(code, timeSpent, tabSwitches, copyPasteAttempts, false);
    }
    
    handleTimeout() {
        const timeSpent = this.getTimeSpent();
        
        if (confirm('Are you sure you want to mark this question as timed out? You will not be able to submit an answer.')) {
            this.submitAnswer('', timeSpent, 0, 0, true);
        }
    }
    
    handleKeyboardShortcuts(e) {
        // Ctrl/Cmd + Enter to submit
        if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
            e.preventDefault();
            this.handleSubmit();
        }
        
        // Ctrl/Cmd + S to save
        if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 's') {
            e.preventDefault();
            this.handleSave(e);
        }
    }
    
    submitAnswer(code, timeSpent, tabSwitches, copyPasteAttempts, isTimeout) {
        // Get session info
        const sessionId = this.getSessionId();
        const questionId = this.getQuestionId();
        
        if (!sessionId || !questionId) {
            if (window.showToast) {
                window.showToast('Session information not found. Please refresh and try again.', 'warning');
            }
            return;
        }
        
        // Disable submit button to prevent double submission
        const submitBtn = document.getElementById('submit-btn');
        if (submitBtn) {
            submitBtn.disabled = true;
            submitBtn.innerHTML = '<i class="bi bi-hourglass-split me-2"></i>Submitting...';
        }
        
        // Submit via API
        fetch('/api/question/submit', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                session_id: sessionId,
                question_id: questionId,
                code_submitted: code,
                time_spent_seconds: timeSpent,
                tab_switches: tabSwitches,
                copy_paste_attempts: copyPasteAttempts,
                is_timeout: isTimeout
            })
        })
        .then(async response => {
            if (!response.ok) {
                let message = 'Failed to submit answer';
                try {
                    const data = await response.json();
                    message = data?.detail || message;
                } catch {
                    // Keep default message
                }
                throw new Error(message);
            }
            return response.json();
        })
        .then(data => {
            this.handleSubmissionSuccess(data, isTimeout);
        })
        .catch(error => {
            console.error('Error submitting answer:', error);
            if (window.showToast) {
                window.showToast(`Failed to submit answer: ${error.message || 'Please try again.'}`, 'danger');
            }
            if (submitBtn) {
                submitBtn.disabled = false;
                submitBtn.innerHTML = '<i class="bi bi-check-circle me-2"></i>Submit Answer';
            }
        });
    }
    
    handleSubmissionSuccess(data, isTimeout) {
        // Show completion modal
        const modal = new bootstrap.Modal(document.getElementById('completion-modal'));
        const timeSpentEl = document.getElementById('completion-time-spent');
        const tabSwitchesEl = document.getElementById('completion-tab-switches');
        const copyPasteEl = document.getElementById('completion-copy-paste');
        
        if (timeSpentEl) timeSpentEl.textContent = this.formatTime(this.getTimeSpent());
        if (tabSwitchesEl) tabSwitchesEl.textContent = this.getTabSwitches();
        if (copyPasteEl) copyPasteEl.textContent = this.getCopyPasteAttempts();
        
        modal.show();
        
        // Set up next question button
        const nextBtn = document.getElementById('next-question-btn');
        if (nextBtn) {
            nextBtn.onclick = () => {
                window.location.href = `/question?session_id=${this.getSessionId()}`;
            };
        }
        
        // Set up complete interview button
        const completeBtn = document.getElementById('complete-interview-btn');
        if (completeBtn) {
            completeBtn.onclick = () => {
                this.completeInterview();
            };
        }
        
        // Clear local storage for this question
        this.clearLocalStorage();
    }
    
    completeInterview() {
        const sessionId = this.getSessionId();
        
        fetch(`/api/session/${sessionId}/complete`, {
            method: 'POST'
        })
        .then(response => {
            if (response.ok) {
                window.location.href = `/complete?session_id=${sessionId}`;
            } else {
                if (window.showToast) {
                    window.showToast('Failed to complete interview. Please try again.', 'danger');
                }
            }
        })
        .catch(error => {
            console.error('Error completing interview:', error);
            if (window.showToast) {
                window.showToast('Failed to complete interview. Please try again.', 'danger');
            }
        });
    }
    
    startAutoSave() {
        // Auto-save every 30 seconds
        this.autoSaveTimer = setInterval(() => {
            this.saveEditorState();
        }, 30000);
    }
    
    stopAutoSave() {
        if (this.autoSaveTimer) {
            clearInterval(this.autoSaveTimer);
            this.autoSaveTimer = null;
        }
    }
    
    saveEditorState() {
        const state = {
            language: this.currentLanguage,
            code: this.editor.getValue(),
            cursor: this.editor.getCursor(),
            scroll: this.editor.getScrollInfo()
        };
        
        localStorage.setItem(`editor_state_${this.getSessionId()}_${this.getQuestionId()}`, JSON.stringify(state));
    }
    
    loadSavedCode() {
        const sessionId = this.getSessionId();
        const questionId = this.getQuestionId();
        
        if (!sessionId || !questionId) return;
        
        const savedState = localStorage.getItem(`editor_state_${sessionId}_${questionId}`);
        
        if (savedState) {
            try {
                const state = JSON.parse(savedState);
                
                // Restore language
                if (state.language) {
                    this.switchLanguage(state.language);
                    document.getElementById('language-select').value = state.language;
                }
                
                // Restore code
                if (state.code) {
                    this.editor.setValue(state.code);
                }
                
                // Restore cursor position
                if (state.cursor) {
                    this.editor.setCursor(state.cursor);
                }
                
                // Restore scroll position
                if (state.scroll) {
                    this.editor.scrollTo(state.scroll.left, state.scroll.top);
                }
                
                console.log('Editor state restored from localStorage');
            } catch (error) {
                console.error('Error loading saved editor state:', error);
            }
        }
    }
    
    saveToLocalStorage() {
        const sessionId = this.getSessionId();
        const questionId = this.getQuestionId();
        
        if (sessionId && questionId) {
            localStorage.setItem(`code_${sessionId}_${questionId}`, this.editor.getValue());
        }
    }
    
    clearLocalStorage() {
        const sessionId = this.getSessionId();
        const questionId = this.getQuestionId();
        
        if (sessionId && questionId) {
            localStorage.removeItem(`code_${sessionId}_${questionId}`);
            localStorage.removeItem(`editor_state_${sessionId}_${questionId}`);
        }
    }
    
    applyCustomStyling() {
        // Add custom CSS classes
        const cmWrapper = this.editor.getWrapperElement();
        cmWrapper.classList.add('interview-editor');
        
        // Add watermark or branding
        this.addEditorWatermark();
    }
    
    addEditorWatermark() {
        // Add a subtle watermark to the editor
        const cmWrapper = this.editor.getWrapperElement();
        const watermark = document.createElement('div');
        watermark.className = 'editor-watermark';
        watermark.textContent = 'Interview Platform';
        watermark.style.cssText = `
            position: absolute;
            bottom: 10px;
            right: 10px;
            opacity: 0.1;
            font-size: 2rem;
            font-weight: bold;
            pointer-events: none;
            user-select: none;
            z-index: 1;
        `;
        cmWrapper.appendChild(watermark);
    }
    
    showSaveNotification() {
        // Create a temporary save notification
        const notification = document.createElement('div');
        notification.className = 'save-notification';
        notification.innerHTML = `
            <div class="alert alert-success alert-dismissible fade show" role="alert">
                <i class="bi bi-check-circle me-2"></i>
                Code saved successfully
                <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
            </div>
        `;
        
        document.body.appendChild(notification);
        
        // Remove after 2 seconds
        setTimeout(() => {
            notification.remove();
        }, 2000);
    }
    
    // Utility methods
    getSessionId() {
        if (this.sessionId) return this.sessionId;
        
        const urlParams = new URLSearchParams(window.location.search);
        this.sessionId = urlParams.get('session_id');
        
        if (!this.sessionId) {
            const sessionData = localStorage.getItem('currentSession');
            if (sessionData) {
                this.sessionId = JSON.parse(sessionData).sessionId;
            }
        }
        
        return this.sessionId;
    }
    
    getQuestionId() {
        if (this.questionId) return this.questionId;
        
        // Try to get from URL params or data attributes
        const urlParams = new URLSearchParams(window.location.search);
        this.questionId = urlParams.get('question_id');
        
        if (!this.questionId) {
            const questionIdEl = document.getElementById('current-question-id');
            if (questionIdEl && questionIdEl.textContent !== '-') {
                this.questionId = questionIdEl.textContent;
            }
        }
        
        return this.questionId;
    }
    
    getTimeSpent() {
        // Get time from timer component
        const timeEl = document.getElementById('time-spent');
        if (timeEl) {
            const timeText = timeEl.textContent;
            // Parse time format MM:SS
            const [minutes, seconds] = timeText.split(':').map(Number);
            return (minutes * 60) + seconds;
        }
        return 0;
    }
    
    getTabSwitches() {
        const tabEl = document.getElementById('tab-switches');
        return tabEl ? parseInt(tabEl.textContent) : 0;
    }
    
    getCopyPasteAttempts() {
        // This would be tracked by the anti-cheat system
        return 0;
    }
    
    formatTime(seconds) {
        const hours = Math.floor(seconds / 3600);
        const minutes = Math.floor((seconds % 3600) / 60);
        const secs = seconds % 60;
        return `${hours.toString().padStart(2, '0')}:${minutes.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
    }
    
    destroy() {
        this.stopAutoSave();
        if (this.editor) {
            this.editor.toTextArea();
        }
    }
}

// Initialize editor when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    if (document.getElementById('code-editor')) {
        window.interviewEditor = new InterviewEditor();
    }
});

// Export for use in other scripts
if (typeof module !== 'undefined' && module.exports) {
    module.exports = InterviewEditor;
}