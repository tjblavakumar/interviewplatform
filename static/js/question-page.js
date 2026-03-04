/**
 * Question page initialization and data loading
 */

async function initializeQuestionPage() {
    const urlParams = new URLSearchParams(window.location.search);
    const sessionId = urlParams.get('session_id');

    if (!sessionId) {
        window.location.href = '/';
        return;
    }

    document.getElementById('session-id').textContent = sessionId;

    try {
        const category = getPreferredCategory();
        let response = await fetchQuestion(sessionId, category);

        if (!response.ok && category) {
            response = await fetchQuestion(sessionId, '');
        }

        if (!response.ok) {
            const message = await getApiErrorMessage(response, 'Failed to load question');
            throw new Error(message);
        }

        const data = await response.json();
        const question = data.question;

        document.getElementById('question-title').textContent = question.title;
        document.getElementById('question-text').textContent = question.description;
        document.getElementById('category-badge').textContent = (question.category || '').toUpperCase();
        document.getElementById('difficulty-badge').textContent = question.difficulty || 'medium';
        document.getElementById('current-question-id').textContent = question.id;

        const candidateNameEl = document.getElementById('candidate-name');
        const sessionData = getCurrentSessionData();
        if (candidateNameEl) {
            candidateNameEl.textContent = sessionData?.candidateName || 'Unknown Candidate';
        }

        const languageSelect = document.getElementById('language-select');
        if (languageSelect && question.category) {
            languageSelect.value = question.category;
            languageSelect.dispatchEvent(new Event('change'));
        }

        const timeRemainingEl = document.getElementById('time-remaining');
        if (timeRemainingEl && question.time_limit_minutes) {
            const totalSeconds = question.time_limit_minutes * 60;
            const mm = String(Math.floor(totalSeconds / 60)).padStart(2, '0');
            const ss = String(totalSeconds % 60).padStart(2, '0');
            timeRemainingEl.textContent = `${mm}:${ss}`;
        }
    } catch (error) {
        console.error('Question initialization failed:', error);
        showPageError(error.message || 'Failed to load question. Please try again.');
        if (window.showToast) {
            window.showToast(error.message || 'Failed to load question. Please try again.', 'danger');
        }
    }
}

async function fetchQuestion(sessionId, category) {
    const query = new URLSearchParams({ session_id: sessionId });
    if (category) {
        query.set('category', category);
    }
    return fetch(`/api/question/random?${query.toString()}`);
}

async function getApiErrorMessage(response, fallbackMessage) {
    try {
        const data = await response.json();
        return data?.detail || fallbackMessage;
    } catch {
        return fallbackMessage;
    }
}

function showPageError(message) {
    const questionTextEl = document.getElementById('question-text');
    if (questionTextEl) {
        questionTextEl.innerHTML = `
            <div class="alert alert-danger mb-0" role="alert">
                <strong>Unable to load question:</strong> ${message}
            </div>
        `;
    }

    const submitBtn = document.getElementById('submit-btn');
    if (submitBtn) {
        submitBtn.disabled = true;
    }
}

function initializeTimer() {
    if (!window.interviewTimer && (document.getElementById('time-remaining') || document.getElementById('time-spent'))) {
        window.interviewTimer = new InterviewTimer();
    }
}

function initializeAntiCheat() {
    if (!window.antiCheatSystem && window.location.pathname.includes('/question')) {
        window.antiCheatSystem = new AntiCheatSystem();
    }
}

function initializeEditor() {
    if (!window.interviewEditor && document.getElementById('code-editor')) {
        window.interviewEditor = new InterviewEditor();
    }
}

function getCurrentSessionData() {
    const raw = localStorage.getItem('currentSession');
    if (!raw) {
        return null;
    }
    try {
        return JSON.parse(raw);
    } catch {
        return null;
    }
}

function getPreferredCategory() {
    const sessionData = getCurrentSessionData();
    return sessionData?.category || '';
}
