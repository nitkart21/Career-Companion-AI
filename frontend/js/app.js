/**
 * AI Career Companion - Main Application JavaScript
 * Handles navigation, API calls, and global state
 */

// API Configuration
const API_BASE = 'http://localhost:5000/api';

// Global State
const AppState = {
    currentSection: 'home',
    resumeId: null,
    resumeData: null,
    sessionId: null,
    interviewMode: 'chat'
};

// ============================
// Navigation
// ============================

function navigateTo(sectionId) {
    // Hide all sections
    document.querySelectorAll('.section').forEach(section => {
        section.classList.remove('active');
    });

    // Show target section
    const targetSection = document.getElementById(sectionId);
    if (targetSection) {
        targetSection.classList.add('active');
    }

    // Update nav links
    document.querySelectorAll('.nav-link').forEach(link => {
        link.classList.remove('active');
        if (link.dataset.section === sectionId) {
            link.classList.add('active');
        }
    });

    AppState.currentSection = sectionId;
}

// ============================
// API Helpers
// ============================

async function apiRequest(endpoint, options = {}) {
    try {
        const url = `${API_BASE}${endpoint}`;
        const response = await fetch(url, {
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            },
            ...options
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || 'Request failed');
        }

        return data;
    } catch (error) {
        console.error('API Error:', error);
        throw error;
    }
}

// ============================
// Toast Notifications
// ============================

function showToast(message, type = 'info') {
    const container = document.getElementById('toastContainer');

    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.innerHTML = `
        <span>${getToastIcon(type)}</span>
        <span>${message}</span>
    `;

    container.appendChild(toast);

    // Auto remove after 4 seconds
    setTimeout(() => {
        toast.style.animation = 'slideIn 0.3s ease reverse';
        setTimeout(() => toast.remove(), 300);
    }, 4000);
}

function getToastIcon(type) {
    const icons = {
        success: '✓',
        error: '✕',
        info: 'ℹ',
        warning: '⚠'
    };
    return icons[type] || icons.info;
}

// ============================
// Loading States
// ============================

function setLoading(button, loading) {
    const loader = button.querySelector('.loader');
    const text = button.querySelector('span:not(.loader)');

    if (loading) {
        button.disabled = true;
        if (loader) loader.classList.remove('hidden');
        if (text) text.style.opacity = '0.5';
    } else {
        button.disabled = false;
        if (loader) loader.classList.add('hidden');
        if (text) text.style.opacity = '1';
    }
}

// ============================
// Utility Functions
// ============================

function formatScore(score) {
    if (score >= 85) return { class: 'excellent', label: 'Excellent' };
    if (score >= 70) return { class: 'good', label: 'Good' };
    if (score >= 55) return { class: 'average', label: 'Average' };
    return { class: 'poor', label: 'Needs Work' };
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// ============================
// Event Listeners
// ============================

document.addEventListener('DOMContentLoaded', () => {
    // Navigation links
    document.querySelectorAll('.nav-link').forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            const section = link.dataset.section;
            if (section) navigateTo(section);
        });
    });

    // File upload drag and drop
    const uploadArea = document.getElementById('uploadArea');
    if (uploadArea) {
        uploadArea.addEventListener('dragover', (e) => {
            e.preventDefault();
            uploadArea.classList.add('drag-over');
        });

        uploadArea.addEventListener('dragleave', () => {
            uploadArea.classList.remove('drag-over');
        });

        uploadArea.addEventListener('drop', (e) => {
            e.preventDefault();
            uploadArea.classList.remove('drag-over');

            const files = e.dataTransfer.files;
            if (files.length > 0) {
                handleFileSelect(files[0]);
            }
        });

        uploadArea.addEventListener('click', () => {
            document.getElementById('resumeFile').click();
        });
    }

    // File input change
    const fileInput = document.getElementById('resumeFile');
    if (fileInput) {
        fileInput.addEventListener('change', (e) => {
            if (e.target.files.length > 0) {
                handleFileSelect(e.target.files[0]);
            }
        });
    }

    // Enter key for text inputs
    const userAnswer = document.getElementById('userAnswer');
    if (userAnswer) {
        userAnswer.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                submitAnswer();
            }
        });
    }
});

// ============================
// File Handling
// ============================

function handleFileSelect(file) {
    if (!file) return;

    if (file.type !== 'application/pdf') {
        showToast('Please upload a PDF file', 'error');
        return;
    }

    // Update UI — keep file input so user can change later
    const uploadArea = document.getElementById('uploadArea');
    const uploadContent = uploadArea.querySelector('.upload-content');

    uploadContent.innerHTML = `
        <div class="upload-icon">📄</div>
        <h3>${escapeHtml(file.name)}</h3>
        <p>File ready for analysis</p>
        <input type="file" id="resumeFile" accept=".pdf" hidden>
        <button class="btn btn-secondary btn-sm" onclick="resetResumeUpload()" style="margin-top: 8px; font-size: 0.85rem; padding: 6px 16px;">
            🔄 Change Resume
        </button>
    `;

    // Re-attach file input listener
    const newFileInput = document.getElementById('resumeFile');
    newFileInput.addEventListener('change', (e) => {
        if (e.target.files[0]) handleFileSelect(e.target.files[0]);
    });

    // Enable analyze button
    document.getElementById('analyzeBtn').disabled = false;

    // Store file for upload
    window.selectedFile = file;

    showToast('Resume selected', 'success');
}

function resetResumeUpload() {
    // Reset the upload area UI
    const uploadArea = document.getElementById('uploadArea');
    const uploadContent = uploadArea.querySelector('.upload-content');
    uploadContent.innerHTML = `
        <div class="upload-icon">📄</div>
        <h3>Drop your resume here</h3>
        <p>or click to browse (PDF only)</p>
        <input type="file" id="resumeFile" accept=".pdf" hidden>
        <button class="btn btn-primary" onclick="document.getElementById('resumeFile').click()">
            Select PDF
        </button>
    `;

    // Re-attach file input listener
    const newFileInput = document.getElementById('resumeFile');
    newFileInput.addEventListener('change', (e) => {
        if (e.target.files[0]) handleFileSelect(e.target.files[0]);
    });

    // Disable analyze button
    document.getElementById('analyzeBtn').disabled = true;

    // Hide results
    const resultsArea = document.getElementById('resultsArea');
    if (resultsArea) resultsArea.classList.add('hidden');

    // Clear stored data
    window.selectedFile = null;
    AppState.resumeId = null;
    AppState.resumeData = null;

    showToast('Ready for a new resume', 'info');
}

// Export functions for global access
window.navigateTo = navigateTo;
window.apiRequest = apiRequest;
window.showToast = showToast;
window.setLoading = setLoading;
window.formatScore = formatScore;
window.escapeHtml = escapeHtml;
window.resetResumeUpload = resetResumeUpload;
window.AppState = AppState;
