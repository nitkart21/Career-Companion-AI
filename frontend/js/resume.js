/**
 * AI Career Companion - Resume Module
 * Handles resume upload, analysis, and job recommendations
 */

// ============================
// Resume Analysis
// ============================

async function analyzeResume() {
    const file = window.selectedFile;
    if (!file) {
        showToast('Please select a resume file first', 'error');
        return;
    }

    const analyzeBtn = document.getElementById('analyzeBtn');
    setLoading(analyzeBtn, true);

    try {
        // Prepare form data
        const formData = new FormData();
        formData.append('file', file);

        const jobRole = document.getElementById('jobRole').value;
        const jobDesc = document.getElementById('jobDesc').value;

        if (jobRole) formData.append('job_role', jobRole);
        if (jobDesc) formData.append('job_description', jobDesc);

        // Upload and analyze
        const response = await fetch(`${API_BASE}/resume/upload`, {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || 'Analysis failed');
        }

        // Store resume data
        AppState.resumeId = data.resume_id;
        AppState.resumeData = data;

        // Display results
        displayAnalysisResults(data);

        showToast('Resume analyzed successfully!', 'success');

    } catch (error) {
        console.error('Analysis error:', error);
        showToast(error.message || 'Failed to analyze resume', 'error');
    } finally {
        setLoading(analyzeBtn, false);
    }
}

function displayAnalysisResults(data) {
    const resultsArea = document.getElementById('resultsArea');
    resultsArea.classList.remove('hidden');

    // Display ATS Score
    displayATSScore(data.ats_analysis);

    // Display Skills
    displaySkills(data.extracted_data.skills);

    // Display Keywords
    displayKeywords(data.ats_analysis.keyword_analysis);

    // Display Suggestions
    displaySuggestions(data.ats_analysis.suggestions);

    // Scroll to results
    resultsArea.scrollIntoView({ behavior: 'smooth' });
}

function displayATSScore(analysis) {
    const score = analysis.score || 0;
    const scoreValue = document.getElementById('atsScore');
    const scoreCircle = document.getElementById('scoreCircle');

    // Animate score
    let currentScore = 0;
    const increment = score / 50;
    const animateScore = () => {
        if (currentScore < score) {
            currentScore += increment;
            scoreValue.textContent = Math.round(currentScore);

            // Update circle
            const offset = 283 - (283 * currentScore / 100);
            scoreCircle.style.strokeDashoffset = offset;

            requestAnimationFrame(animateScore);
        } else {
            scoreValue.textContent = Math.round(score);
        }
    };
    animateScore();

    // Add gradient definition if not exists
    if (!document.getElementById('scoreGradient')) {
        const svg = scoreCircle.closest('svg');
        const defs = document.createElementNS('http://www.w3.org/2000/svg', 'defs');
        defs.innerHTML = `
            <linearGradient id="scoreGradient" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" style="stop-color:#6366f1"/>
                <stop offset="50%" style="stop-color:#8b5cf6"/>
                <stop offset="100%" style="stop-color:#a855f7"/>
            </linearGradient>
        `;
        svg.insertBefore(defs, svg.firstChild);
    }

    // Display breakdown
    const breakdownContainer = document.getElementById('scoreBreakdown');
    const breakdown = analysis.breakdown || {};

    breakdownContainer.innerHTML = `
        <div class="breakdown-item">
            <span>Keywords</span>
            <span>${breakdown.keyword_match || 0}%</span>
        </div>
        <div class="breakdown-item">
            <span>Skills</span>
            <span>${breakdown.skills || 0}%</span>
        </div>
        <div class="breakdown-item">
            <span>Action Verbs</span>
            <span>${breakdown.action_verbs || 0}%</span>
        </div>
        <div class="breakdown-item">
            <span>Formatting</span>
            <span>${breakdown.formatting || 0}%</span>
        </div>
    `;
}

function displaySkills(skills) {
    const container = document.getElementById('skillsContainer');
    const techSkills = skills?.technical || [];
    const softSkills = skills?.soft || [];

    let html = '';

    techSkills.forEach(skill => {
        html += `<span class="skill-tag">${escapeHtml(skill)}</span>`;
    });

    softSkills.forEach(skill => {
        html += `<span class="skill-tag soft">${escapeHtml(skill)}</span>`;
    });

    if (!html) {
        html = '<p class="text-muted">No skills extracted</p>';
    }

    container.innerHTML = html;
}

function displayKeywords(keywordAnalysis) {
    const container = document.getElementById('keywordsGrid');
    const matched = keywordAnalysis?.matched || [];
    const missing = keywordAnalysis?.missing || [];

    container.innerHTML = `
        <div class="keywords-section">
            <h4>✓ Matched Keywords (${matched.length})</h4>
            <div>
                ${matched.map(k => `<span class="keyword-tag matched">${escapeHtml(k)}</span>`).join('')}
            </div>
        </div>
        <div class="keywords-section">
            <h4>✕ Missing Keywords (${missing.length})</h4>
            <div>
                ${missing.map(k => `<span class="keyword-tag missing">${escapeHtml(k)}</span>`).join('')}
            </div>
        </div>
    `;
}

function displaySuggestions(suggestions) {
    const container = document.getElementById('suggestionsList');

    if (!suggestions || suggestions.length === 0) {
        container.innerHTML = '<p>No suggestions - your resume looks good!</p>';
        return;
    }

    let html = '';
    suggestions.forEach(s => {
        const priority = s.priority?.toLowerCase() || 'medium';
        html += `
            <div class="suggestion-item ${priority}">
                <div>
                    <div class="suggestion-category">${escapeHtml(s.category)}</div>
                    <div class="suggestion-text">${escapeHtml(s.suggestion)}</div>
                </div>
            </div>
        `;
    });

    container.innerHTML = html;
}

// ============================
// Job Recommendations
// ============================

async function getRecommendations() {
    if (!AppState.resumeId) {
        showToast('Please upload your resume first', 'error');
        navigateTo('analyzer');
        return;
    }

    try {
        const data = await apiRequest('/jobs/recommend', {
            method: 'POST',
            body: JSON.stringify({
                resume_id: AppState.resumeId,
                limit: 5
            })
        });

        displayJobRecommendations(data.recommendations);

    } catch (error) {
        console.error('Recommendation error:', error);
        showToast('Failed to get recommendations', 'error');
    }
}

async function searchJobs() {
    const searchInput = document.getElementById('jobSearchInput');
    const role = searchInput.value.trim();

    if (!role) {
        // Load all jobs if no search term
        try {
            const data = await apiRequest('/jobs/all');
            displayJobsList(data.jobs);
        } catch (error) {
            showToast('Failed to load jobs', 'error');
        }
        return;
    }

    try {
        const data = await apiRequest(`/jobs/search?role=${encodeURIComponent(role)}`);
        displayJobsList(data.jobs);
    } catch (error) {
        showToast('Failed to search jobs', 'error');
    }
}

function displayJobRecommendations(recommendations) {
    const container = document.getElementById('jobsList');

    if (!recommendations || recommendations.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <p>No matching jobs found</p>
            </div>
        `;
        return;
    }

    let html = '';
    recommendations.forEach(rec => {
        const job = rec.job;
        const scoreInfo = formatScore(rec.match_score);

        html += `
            <div class="job-card">
                <div class="job-header">
                    <div>
                        <div class="job-title">${escapeHtml(job.title)}</div>
                        <div class="job-company">${escapeHtml(job.company)}</div>
                    </div>
                    <div class="job-match-score">${Math.round(rec.match_score)}% Match</div>
                </div>
                <div class="job-details">
                    <span>📍 ${escapeHtml(job.location)}</span>
                    <span>💼 ${escapeHtml(job.type)}</span>
                    <span>💰 ${escapeHtml(job.salary_range)}</span>
                </div>
                <p style="color: var(--text-secondary); margin-bottom: var(--spacing-md);">
                    ${escapeHtml(rec.reason)}
                </p>
                <div class="job-skills">
                    ${rec.matched_skills.map(s => `<span class="job-skill matched">${escapeHtml(s)}</span>`).join('')}
                    ${rec.missing_skills.map(s => `<span class="job-skill">${escapeHtml(s)}</span>`).join('')}
                </div>
            </div>
        `;
    });

    container.innerHTML = html;
}

function displayJobsList(jobs) {
    const container = document.getElementById('jobsList');

    if (!jobs || jobs.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <p>No jobs found</p>
            </div>
        `;
        return;
    }

    let html = '';
    jobs.forEach(job => {
        html += `
            <div class="job-card">
                <div class="job-header">
                    <div>
                        <div class="job-title">${escapeHtml(job.title)}</div>
                        <div class="job-company">${escapeHtml(job.company)}</div>
                    </div>
                </div>
                <div class="job-details">
                    <span>📍 ${escapeHtml(job.location)}</span>
                    <span>💼 ${escapeHtml(job.type)}</span>
                    <span>💰 ${escapeHtml(job.salary_range)}</span>
                    <span>📊 ${escapeHtml(job.experience_level)}</span>
                </div>
                <p style="color: var(--text-secondary); margin-bottom: var(--spacing-md);">
                    ${escapeHtml(job.description)}
                </p>
                <div class="job-skills">
                    ${job.required_skills.map(s => `<span class="job-skill">${escapeHtml(s)}</span>`).join('')}
                </div>
            </div>
        `;
    });

    container.innerHTML = html;
}

// Export functions
window.analyzeResume = analyzeResume;
window.getRecommendations = getRecommendations;
window.searchJobs = searchJobs;
