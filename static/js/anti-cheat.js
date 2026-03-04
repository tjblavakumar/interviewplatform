/**
 * Anti-Cheat functionality for Technical Interview Platform
 * Handles copy/paste detection, tab switching, and suspicious activity monitoring
 */

class AntiCheatSystem {
    constructor() {
        this.sessionId = null;
        this.tabSwitches = 0;
        this.copyAttempts = 0;
        this.pasteAttempts = 0;
        this.suspiciousActivity = [];
        this.watermarkInterval = null;
        this.fullscreenCheckInterval = null;
        this.lastActivityTime = Date.now();
        this.activityTimer = null;
        this.lastEventTimes = {};
        this.lastEventSignatures = {};
        
        this.init();
    }
    
    init() {
        this.getSessionId();
        this.setupEventListeners();
        this.startMonitoring();
        this.addWatermark();
        this.checkFullscreen();
        
        // Start periodic checks
        this.watermarkInterval = setInterval(() => this.updateWatermark(), 5000);
        this.fullscreenCheckInterval = setInterval(() => this.checkFullscreen(), 1000);
    }
    
    getSessionId() {
        const urlParams = new URLSearchParams(window.location.search);
        this.sessionId = urlParams.get('session_id');
        
        if (!this.sessionId) {
            const sessionData = localStorage.getItem('currentSession');
            if (sessionData) {
                this.sessionId = JSON.parse(sessionData).sessionId;
            }
        }
    }
    
    setupEventListeners() {
        // Copy detection
        document.addEventListener('copy', this.handleCopy.bind(this), true);
        document.addEventListener('cut', this.handleCopy.bind(this), true);
        
        // Paste detection
        document.addEventListener('paste', this.handlePaste.bind(this), true);
        
        // Selection detection
        document.addEventListener('selectionchange', this.handleSelectionChange.bind(this));
        
        // Context menu prevention
        document.addEventListener('contextmenu', this.handleContextMenu.bind(this), true);
        
        // Keyboard shortcuts
        document.addEventListener('keydown', this.handleKeyDown.bind(this), true);
        
        // Mouse events for activity tracking
        document.addEventListener('mousemove', this.handleActivity.bind(this));
        document.addEventListener('mousedown', this.handleActivity.bind(this));
        document.addEventListener('keypress', this.handleActivity.bind(this));
        
        // Window/tab events
        document.addEventListener('visibilitychange', this.handleVisibilityChange.bind(this));
        window.addEventListener('blur', this.handleWindowBlur.bind(this));
        window.addEventListener('focus', this.handleWindowFocus.bind(this));
        
        // Before unload detection
        window.addEventListener('beforeunload', this.handleBeforeUnload.bind(this));
        
        // DevTools detection
        this.setupDevToolsDetection();
    }
    
    startMonitoring() {
        // Start activity monitoring
        this.activityTimer = setInterval(() => {
            this.checkInactivity();
        }, 10000); // Check every 10 seconds
        
        // Log initial anti-cheat status
        this.logAntiCheatEvent('session_start', {
            timestamp: new Date().toISOString(),
            user_agent: navigator.userAgent,
            screen_resolution: `${screen.width}x${screen.height}`,
            viewport_size: `${window.innerWidth}x${window.innerHeight}`
        });
    }
    
    handleCopy(e) {
        this.copyAttempts++;
        this.logAntiCheatEvent('copy_attempt', {
            timestamp: new Date().toISOString(),
            target: e.target.tagName,
            selection: window.getSelection().toString().substring(0, 100)
        });
        
        e.preventDefault();
        
        this.showAntiCheatWarning('Copy operation detected and logged');
    }
    
    handlePaste(e) {
        this.pasteAttempts++;
        this.logAntiCheatEvent('paste_attempt', {
            timestamp: new Date().toISOString(),
            target: e.target.tagName,
            clipboard_data: e.clipboardData ? e.clipboardData.getData('text') : 'unavailable'
        });
        
        e.preventDefault();
        
        this.showAntiCheatWarning('Paste operation detected and logged');
    }
    
    handleSelectionChange() {
        const selection = window.getSelection();
        if (selection.toString().length > 0) {
            this.logAntiCheatEvent('text_selection', {
                timestamp: new Date().toISOString(),
                selection_length: selection.toString().length,
                selection_text: selection.toString().substring(0, 50)
            });
        }
    }
    
    handleContextMenu(e) {
        // Prevent right-click context menu
        e.preventDefault();
        this.logAntiCheatEvent('context_menu_blocked', {
            timestamp: new Date().toISOString(),
            target: e.target.tagName,
            coordinates: `${e.clientX},${e.clientY}`
        });
    }
    
    handleKeyDown(e) {
        // Detect common cheating shortcuts
        const key = e.key.toLowerCase();
        const ctrl = e.ctrlKey || e.metaKey;
        const shift = e.shiftKey;
        
        // Ctrl+C, Ctrl+V, Ctrl+X
        if (ctrl && (key === 'c' || key === 'v' || key === 'x')) {
            this.logAntiCheatEvent('shortcut_detected', {
                timestamp: new Date().toISOString(),
                shortcut: `${ctrl ? 'Ctrl+' : ''}${shift ? 'Shift+' : ''}${key.toUpperCase()}`,
                target: e.target.tagName
            });
        }
        
        // F12 (DevTools)
        if (key === 'f12') {
            e.preventDefault();
            this.logAntiCheatEvent('devtools_attempt', {
                timestamp: new Date().toISOString(),
                target: e.target.tagName
            });
        }
        
        // Ctrl+Shift+I (DevTools)
        if (ctrl && shift && key === 'i') {
            e.preventDefault();
            this.logAntiCheatEvent('devtools_attempt', {
                timestamp: new Date().toISOString(),
                target: e.target.tagName
            });
        }
        
        // Ctrl+Shift+J (Console)
        if (ctrl && shift && key === 'j') {
            e.preventDefault();
            this.logAntiCheatEvent('console_attempt', {
                timestamp: new Date().toISOString(),
                target: e.target.tagName
            });
        }
        
        // Ctrl+U (View Source)
        if (ctrl && key === 'u') {
            e.preventDefault();
            this.logAntiCheatEvent('view_source_attempt', {
                timestamp: new Date().toISOString(),
                target: e.target.tagName
            });
        }
    }
    
    handleVisibilityChange() {
        if (document.hidden) {
            this.tabSwitches++;
            this.logAntiCheatEvent('tab_switch', {
                timestamp: new Date().toISOString(),
                hidden: true,
                visibility_state: document.visibilityState
            });
        } else {
            this.logAntiCheatEvent('tab_return', {
                timestamp: new Date().toISOString(),
                hidden: false,
                visibility_state: document.visibilityState
            });
        }
    }
    
    handleWindowBlur() {
        this.logAntiCheatEvent('window_blur', {
            timestamp: new Date().toISOString(),
            target: document.activeElement.tagName
        });
    }
    
    handleWindowFocus() {
        this.logAntiCheatEvent('window_focus', {
            timestamp: new Date().toISOString(),
            target: document.activeElement.tagName
        });
    }
    
    handleBeforeUnload(e) {
        this.logAntiCheatEvent('before_unload', {
            timestamp: new Date().toISOString(),
            type: 'beforeunload'
        });
        
        // Optional: Show warning message
        e.preventDefault();
        e.returnValue = 'Are you sure you want to leave? Your progress may be lost.';
    }
    
    handleActivity() {
        this.lastActivityTime = Date.now();
        
        // Update activity indicator
        const antiCheatInfo = document.getElementById('anti-cheat-info');
        if (antiCheatInfo) {
            antiCheatInfo.style.borderColor = '#28a745';
            antiCheatInfo.style.backgroundColor = '#d4edda';
            antiCheatInfo.innerHTML = `
                <i class="bi bi-shield-check me-2"></i>
                <strong>Anti-Cheat Active:</strong> Activity detected. Copy/paste operations are being monitored.
            `;
        }
        
        // Update tab switch count
        const tabSwitchesEl = document.getElementById('tab-switches');
        if (tabSwitchesEl) {
            tabSwitchesEl.textContent = this.tabSwitches.toString();
        }
        
        // Update anti-cheat count in sidebar
        const antiCheatCountEl = document.getElementById('anti-cheat-count');
        if (antiCheatCountEl) {
            const totalCount = this.tabSwitches + this.copyAttempts + this.pasteAttempts;
            antiCheatCountEl.textContent = totalCount.toString();
        }
    }
    
    checkInactivity() {
        const inactivityTime = Date.now() - this.lastActivityTime;
        const inactivityMinutes = inactivityTime / (1000 * 60);
        
        if (inactivityMinutes > 5) { // 5 minutes of inactivity
            this.logAntiCheatEvent('suspicious_inactivity', {
                timestamp: new Date().toISOString(),
                inactivity_minutes: Math.round(inactivityMinutes),
                last_activity: new Date(this.lastActivityTime).toISOString()
            });
            
            this.showAntiCheatWarning(`Suspicious inactivity detected: ${Math.round(inactivityMinutes)} minutes`);
        }
    }
    
    setupDevToolsDetection() {
        let devtools = {open: false};
        
        const threshold = 160;
        
        setInterval(() => {
            if (
                window.outerHeight - window.innerHeight > threshold ||
                window.outerWidth - window.innerWidth > threshold
            ) {
                if (!devtools.open) {
                    devtools.open = true;
                    this.logAntiCheatEvent('devtools_opened', {
                        timestamp: new Date().toISOString(),
                        outer_height: window.outerHeight,
                        inner_height: window.innerHeight,
                        outer_width: window.outerWidth,
                        inner_width: window.innerWidth
                    });
                    this.showAntiCheatWarning('Developer Tools detected. Please close them.');
                }
            } else {
                if (devtools.open) {
                    devtools.open = false;
                    this.logAntiCheatEvent('devtools_closed', {
                        timestamp: new Date().toISOString()
                    });
                }
            }
        }, 500);
    }
    
    addWatermark() {
        const watermark = document.createElement('div');
        watermark.className = 'watermark';
        watermark.id = 'anti-cheat-watermark';
        watermark.textContent = `Session: ${this.sessionId || 'Unknown'} • ${new Date().toLocaleString()}`;
        
        document.body.appendChild(watermark);
    }
    
    updateWatermark() {
        const watermark = document.getElementById('anti-cheat-watermark');
        if (watermark) {
            watermark.textContent = `Session: ${this.sessionId || 'Unknown'} • ${new Date().toLocaleString()}`;
        }
    }
    
    checkFullscreen() {
        if (!document.fullscreenElement && !document.webkitFullscreenElement && 
            !document.mozFullScreenElement && !document.msFullscreenElement) {
            
            // Not in fullscreen - check if user is trying to take screenshot
            this.logAntiCheatEvent('fullscreen_check', {
                timestamp: new Date().toISOString(),
                fullscreen: false,
                screen_resolution: `${screen.width}x${screen.height}`,
                viewport_size: `${window.innerWidth}x${window.innerHeight}`
            });
        }
    }
    
    logAntiCheatEvent(eventType, details) {
        if (!this.sessionId) return;

        const throttleWindows = {
            fullscreen_check: 60000,
            text_selection: 3000,
            suspicious_inactivity: 60000,
            window_blur: 2000,
            window_focus: 2000,
            tab_return: 2000
        };

        const now = Date.now();
        const throttleWindow = throttleWindows[eventType] || 0;
        const signature = JSON.stringify(details || {});
        const lastEventTime = this.lastEventTimes[eventType] || 0;
        const lastSignature = this.lastEventSignatures[eventType] || '';

        if (throttleWindow > 0) {
            const withinWindow = (now - lastEventTime) < throttleWindow;
            if (withinWindow && signature === lastSignature) {
                return;
            }
        }

        this.lastEventTimes[eventType] = now;
        this.lastEventSignatures[eventType] = signature;
        
        const eventData = {
            session_id: this.sessionId,
            event_type: eventType,
            timestamp: new Date().toISOString(),
            details: details
        };
        
        // Store locally
        this.suspiciousActivity.push(eventData);
        
        // Send to server
        fetch('/api/anti-cheat/log', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(eventData)
        })
        .then(response => {
            if (!response.ok) {
                console.warn('Failed to log anti-cheat event');
            }
        })
        .catch(error => {
            console.error('Error logging anti-cheat event:', error);
        });
    }
    
    showAntiCheatWarning(message) {
        // Create warning notification
        const warning = document.createElement('div');
        warning.className = 'anti-cheat-warning';
        warning.innerHTML = `
            <div class="alert alert-warning alert-dismissible fade show" role="alert">
                <i class="bi bi-shield-exclamation me-2"></i>
                <strong>Anti-Cheat Alert:</strong> ${message}
                <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
            </div>
        `;
        
        document.body.appendChild(warning);
        
        // Remove after 5 seconds
        setTimeout(() => {
            warning.remove();
        }, 5000);
    }
    
    getStatistics() {
        return {
            sessionId: this.sessionId,
            tabSwitches: this.tabSwitches,
            copyAttempts: this.copyAttempts,
            pasteAttempts: this.pasteAttempts,
            totalEvents: this.suspiciousActivity.length,
            lastActivity: new Date(this.lastActivityTime).toISOString()
        };
    }
    
    destroy() {
        // Clear intervals
        if (this.watermarkInterval) {
            clearInterval(this.watermarkInterval);
        }
        if (this.fullscreenCheckInterval) {
            clearInterval(this.fullscreenCheckInterval);
        }
        if (this.activityTimer) {
            clearInterval(this.activityTimer);
        }
        
        // Remove watermark
        const watermark = document.getElementById('anti-cheat-watermark');
        if (watermark) {
            watermark.remove();
        }
    }
}

// Initialize anti-cheat system when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    if (window.location.pathname.includes('/question')) {
        window.antiCheatSystem = new AntiCheatSystem();
    }
});

// Export for use in other scripts
if (typeof module !== 'undefined' && module.exports) {
    module.exports = AntiCheatSystem;
}