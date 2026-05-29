/**
 * AI Career Companion - Interview Module
 * Handles mock interview functionality with chat and voice modes
 */

// ============================
// Interview State
// ============================

let interviewState = {
    sessionId: null,
    mode: 'chat',
    currentQuestion: null,
    questionNumber: 0,
    totalQuestions: 0,
    isRecording: false,
    recognition: null,
    mediaRecorder: null,
    audioChunks: []
};

// ============================
// Interview Setup
// ============================

function setInterviewMode(mode) {
    interviewState.mode = mode;

    document.querySelectorAll('.mode-btn').forEach(btn => {
        btn.classList.remove('active');
        if (btn.dataset.mode === mode) {
            btn.classList.add('active');
        }
    });
}

async function startInterview() {
    if (!AppState.resumeId) {
        showToast('Please upload your resume first', 'error');
        navigateTo('analyzer');
        return;
    }

    const startBtn = document.getElementById('startInterviewBtn');
    startBtn.disabled = true;
    startBtn.textContent = 'Starting...';

    try {
        const jobRole = document.getElementById('interviewRole').value || 'Software Engineer';
        const numQuestions = parseInt(document.getElementById('numQuestions').value) || 10;

        const data = await apiRequest('/interview/start', {
            method: 'POST',
            body: JSON.stringify({
                resume_id: AppState.resumeId,
                job_role: jobRole,
                mode: interviewState.mode,
                num_questions: numQuestions
            })
        });

        // Store session info
        interviewState.sessionId = data.session_id;
        interviewState.totalQuestions = data.total_questions;
        interviewState.questionNumber = 1;
        interviewState.currentQuestion = data.current_question;

        // Switch to chat view
        document.getElementById('interviewSetup').classList.add('hidden');
        document.getElementById('interviewChat').classList.remove('hidden');

        // Display greeting
        addMessage(data.greeting, 'bot');

        // Display first question after a delay
        setTimeout(() => {
            displayQuestion(data.current_question);
        }, 2000);

        showToast('Interview started!', 'success');

    } catch (error) {
        console.error('Start interview error:', error);
        showToast(error.message || 'Failed to start interview', 'error');
        startBtn.disabled = false;
        startBtn.textContent = 'Start Interview';
    }
}

// ============================
// Chat Interface
// ============================

function addMessage(text, type) {
    const messagesContainer = document.getElementById('chatMessages');

    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${type}`;
    messageDiv.textContent = text;

    messagesContainer.appendChild(messageDiv);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

function displayQuestion(questionData) {
    if (!questionData) return;

    // Update progress
    document.getElementById('interviewProgress').textContent =
        `Question ${questionData.question_number} of ${interviewState.totalQuestions}`;

    // Add question message
    addMessage(questionData.question, 'bot');

    interviewState.currentQuestion = questionData;
    interviewState.questionNumber = questionData.question_number;

    // In voice mode, play TTS
    if (interviewState.mode === 'voice') {
        playQuestionAudio();
    }
}

function updateProgress() {
    document.getElementById('interviewProgress').textContent =
        `Question ${interviewState.questionNumber} of ${interviewState.totalQuestions}`;
}

// ============================
// Answer Submission
// ============================

async function submitAnswer() {
    const answerInput = document.getElementById('userAnswer');
    const answer = answerInput.value.trim();

    if (!answer) {
        showToast('Please enter an answer', 'error');
        return;
    }

    if (!interviewState.sessionId) {
        showToast('No active interview session', 'error');
        return;
    }

    // Add user message
    addMessage(answer, 'user');

    // Clear input
    answerInput.value = '';

    try {
        const data = await apiRequest(`/interview/${interviewState.sessionId}/answer`, {
            method: 'POST',
            body: JSON.stringify({ answer })
        });

        if (data.is_complete) {
            // Interview complete - show feedback
            addMessage('Thank you for completing the interview! Generating your feedback...', 'bot');
            setTimeout(() => {
                showInterviewFeedback();
            }, 1500);
        } else {
            // Show follow-up if available
            if (data.follow_up) {
                addMessage(data.follow_up, 'bot');
            }

            // Show next question after delay
            setTimeout(() => {
                displayQuestion(data.next_question);
            }, 1500);
        }

    } catch (error) {
        console.error('Submit answer error:', error);
        showToast('Failed to submit answer', 'error');
    }
}

// ============================
// Voice Features (MediaRecorder + Gemini Transcription)
// ============================

function toggleVoiceInput() {
    if (interviewState.isRecording) {
        stopVoiceRecording();
    } else {
        startVoiceRecording();
    }
}

async function startVoiceRecording() {
    // Request microphone permission and start recording
    let stream;
    try {
        stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    } catch (err) {
        if (err.name === 'NotAllowedError' || err.name === 'PermissionDeniedError') {
            showToast('Microphone permission denied. Please allow mic access in your browser settings.', 'error');
        } else if (err.name === 'NotFoundError') {
            showToast('No microphone found. Please connect a microphone.', 'error');
        } else {
            showToast(`Microphone error: ${err.message}`, 'error');
        }
        return;
    }

    // Use MediaRecorder to capture audio
    try {
        interviewState.audioChunks = [];
        interviewState.mediaRecorder = new MediaRecorder(stream, {
            mimeType: 'audio/webm;codecs=opus'
        });

        interviewState.mediaRecorder.ondataavailable = (event) => {
            if (event.data.size > 0) {
                interviewState.audioChunks.push(event.data);
            }
        };

        interviewState.mediaRecorder.onstop = async () => {
            // Stop all tracks
            stream.getTracks().forEach(track => track.stop());

            // Combine audio chunks and send to backend for transcription
            const audioBlob = new Blob(interviewState.audioChunks, { type: 'audio/webm' });

            if (audioBlob.size < 1000) {
                showToast('No audio captured. Please speak louder and try again.', 'warning');
                return;
            }

            showToast('Transcribing your answer...', 'info');

            try {
                const formData = new FormData();
                formData.append('audio', audioBlob, 'recording.webm');

                const response = await fetch(`${API_BASE}/interview/transcribe`, {
                    method: 'POST',
                    body: formData
                });

                const data = await response.json();

                if (data.success && data.transcript) {
                    document.getElementById('userAnswer').value = data.transcript;
                    showToast('Transcription complete! Review and click Send.', 'success');
                } else {
                    showToast('Could not transcribe audio. Please try again or type your answer.', 'error');
                }
            } catch (error) {
                console.error('Transcription error:', error);
                showToast('Transcription failed. Please type your answer instead.', 'error');
            }
        };

        interviewState.mediaRecorder.start(1000); // Collect data every 1 second
        interviewState.isRecording = true;

        const voiceBtn = document.getElementById('voiceBtn');
        voiceBtn.classList.add('recording');
        voiceBtn.textContent = '🔴';
        showToast('🎤 Recording... Click 🔴 to stop and transcribe.', 'info');

    } catch (e) {
        console.error('MediaRecorder error:', e);
        stream.getTracks().forEach(track => track.stop());
        showToast('Could not start recording. Please try again.', 'error');
    }
}

function stopVoiceRecording() {
    if (interviewState.mediaRecorder && interviewState.mediaRecorder.state !== 'inactive') {
        interviewState.mediaRecorder.stop();
    }
    interviewState.isRecording = false;
    const voiceBtn = document.getElementById('voiceBtn');
    voiceBtn.classList.remove('recording');
    voiceBtn.textContent = '🎤';
}

async function playQuestionAudio() {
    if (!interviewState.sessionId) return;

    try {
        const response = await fetch(`${API_BASE}/interview/${interviewState.sessionId}/tts`);

        if (response.ok) {
            const blob = await response.blob();
            const audio = new Audio(URL.createObjectURL(blob));
            audio.play();
        }
    } catch (error) {
        console.error('TTS error:', error);
        // Fallback to browser TTS
        if ('speechSynthesis' in window) {
            const utterance = new SpeechSynthesisUtterance(interviewState.currentQuestion?.question || '');
            speechSynthesis.speak(utterance);
        }
    }
}

// ============================
// Interview Feedback
// ============================

async function showInterviewFeedback() {
    try {
        const data = await apiRequest(`/interview/${interviewState.sessionId}/feedback`);

        // Hide chat, show feedback
        document.getElementById('interviewChat').classList.add('hidden');
        document.getElementById('interviewFeedback').classList.remove('hidden');

        displayFeedback(data.feedback);

    } catch (error) {
        console.error('Feedback error:', error);
        showToast('Failed to get feedback', 'error');
    }
}

function displayFeedback(feedback) {
    const container = document.getElementById('feedbackContent');

    const scores = feedback.scores;
    const getScoreClass = (score) => {
        if (score >= 85) return 'excellent';
        if (score >= 70) return 'good';
        if (score >= 55) return 'average';
        return 'poor';
    };

    let html = `
        <!-- Scores -->
        <div class="feedback-scores">
            <div class="score-item">
                <span class="score-label">Technical Knowledge</span>
                <span class="score-number ${getScoreClass(scores.technical_knowledge)}">${Math.round(scores.technical_knowledge)}</span>
            </div>
            <div class="score-item">
                <span class="score-label">Communication</span>
                <span class="score-number ${getScoreClass(scores.communication_skills)}">${Math.round(scores.communication_skills)}</span>
            </div>
            <div class="score-item">
                <span class="score-label">Role Readiness</span>
                <span class="score-number ${getScoreClass(scores.role_readiness)}">${Math.round(scores.role_readiness)}</span>
            </div>
            <div class="score-item">
                <span class="score-label">Overall</span>
                <span class="score-number ${getScoreClass(scores.overall_score)}">${Math.round(scores.overall_score)}</span>
            </div>
        </div>
        
        <!-- Verdict -->
        <div class="feedback-section">
            <div class="result-card" style="text-align: center; border-left: 4px solid var(--accent-primary);">
                <h3>${feedback.final_verdict?.status || 'Complete'}</h3>
                <p style="color: var(--text-secondary);">${feedback.final_verdict?.message || ''}</p>
            </div>
        </div>
        
        <!-- Strengths -->
        <div class="feedback-section">
            <h4>💪 Strengths</h4>
            <ul class="feedback-list">
                ${(feedback.strengths || []).map(s => `<li>${escapeHtml(s)}</li>`).join('')}
            </ul>
        </div>
        
        <!-- Areas for Improvement -->
        <div class="feedback-section">
            <h4>📈 Areas to Improve</h4>
            <ul class="feedback-list">
                ${(feedback.weaknesses || []).map(w => `<li>${escapeHtml(w)}</li>`).join('')}
            </ul>
        </div>
        
        <!-- Improvement Roadmap -->
        <div class="feedback-section">
            <h4>🗺️ Improvement Roadmap</h4>
            <div class="feedback-roadmap">${escapeHtml(feedback.improvement_roadmap || '')}</div>
        </div>
    `;

    // Add question-by-question feedback if available
    if (feedback.question_feedback && feedback.question_feedback.length > 0) {
        html += `
            <div class="feedback-section">
                <h4>📝 Question-by-Question Feedback</h4>
                ${feedback.question_feedback.map((qf, i) => `
                    <div class="result-card" style="margin-bottom: var(--spacing-md);">
                        <strong>Q${i + 1}: ${escapeHtml(qf.question)}</strong>
                        <p style="color: var(--text-secondary); margin: var(--spacing-sm) 0;">
                            Your answer: "${escapeHtml(qf.your_answer?.substring(0, 100))}..."
                        </p>
                        <p>Score: <span class="${getScoreClass(qf.score)}">${Math.round(qf.score)}/100</span></p>
                        ${qf.feedback?.ideal_answer_hint ? `<p style="color: var(--text-muted); font-size: 0.9rem;">💡 ${escapeHtml(qf.feedback.ideal_answer_hint)}</p>` : ''}
                    </div>
                `).join('')}
            </div>
        `;
    }

    container.innerHTML = html;
}

// ============================
// Interview Controls
// ============================

function endInterview() {
    if (confirm('Are you sure you want to end the interview?')) {
        showInterviewFeedback();
    }
}

function restartInterview() {
    // Reset state
    interviewState = {
        sessionId: null,
        mode: 'chat',
        currentQuestion: null,
        questionNumber: 0,
        totalQuestions: 0,
        isRecording: false,
        recognition: null,
        mediaRecorder: null,
        audioChunks: []
    };

    // Clear chat messages
    document.getElementById('chatMessages').innerHTML = '';

    // Reset UI
    document.getElementById('interviewChat').classList.add('hidden');
    document.getElementById('interviewFeedback').classList.add('hidden');
    document.getElementById('interviewSetup').classList.remove('hidden');

    // Reset start button
    const startBtn = document.getElementById('startInterviewBtn');
    startBtn.disabled = false;
    startBtn.textContent = 'Start Interview';
}

// Export functions
window.setInterviewMode = setInterviewMode;
window.startInterview = startInterview;
window.submitAnswer = submitAnswer;
window.toggleVoiceInput = toggleVoiceInput;
window.endInterview = endInterview;
window.restartInterview = restartInterview;
