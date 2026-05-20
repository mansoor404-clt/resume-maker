/* ATS Analysis Page JavaScript */

document.addEventListener('DOMContentLoaded', () => {
    initializeATSPage();
});

function initializeATSPage() {
    // Animate score circle
    animateScoreCircle(85);
    
    // Setup optimize button
    const optimizeBtn = document.getElementById('optimizeBtn');
    if (optimizeBtn) {
        optimizeBtn.addEventListener('click', generateSuggestions);
    }
    
    // Apply all button
    const applyAllBtn = document.getElementById('applyAllBtn');
    if (applyAllBtn) {
        applyAllBtn.addEventListener('click', applyAllSuggestions);
    }
    
    // Download report button
    const downloadReportBtn = document.getElementById('downloadReportBtn');
    if (downloadReportBtn) {
        downloadReportBtn.addEventListener('click', downloadReport);
    }
}

function animateScoreCircle(score) {
    const circle = document.getElementById('scoreCircle');
    if (circle) {
        const radius = 90;
        const circumference = 2 * Math.PI * radius;
        const offset = circumference - (score / 100) * circumference;
        
        circle.style.strokeDasharray = circumference;
        circle.style.strokeDashoffset = offset;
    }
}

function generateSuggestions() {
    // Fetch ATS analysis data
    fetch('/api/ats-analysis', {
        method: 'GET',
        headers: { 'Content-Type': 'application/json' }
    }).then(response => response.json()).then(data => {
        displayAnalysis(data);
    });
}

function displayAnalysis(data) {
    // Update score
    const atsScore = document.getElementById('atsScore');
    if (atsScore) {
        atsScore.textContent = data.score;
        animateScoreCircle(data.score);
    }
    
    // Update status
    const scoreStatus = document.getElementById('scoreStatus');
    if (scoreStatus) {
        if (data.score >= 90) {
            scoreStatus.textContent = 'Excellent - Your resume is highly optimized';
            scoreStatus.style.color = '#10b981';
        } else if (data.score >= 75) {
            scoreStatus.textContent = 'Good - Your resume is well-optimized';
            scoreStatus.style.color = '#3b82f6';
        } else {
            scoreStatus.textContent = 'Needs Improvement - Follow suggestions below';
            scoreStatus.style.color = '#f59e0b';
        }
    }
}

function applyAllSuggestions() {
    fetch('/api/apply-suggestions', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' }
    }).then(response => {
        if (response.ok) {
            alert('Suggestions applied! Redirecting to builder...');
            window.location.href = '/builder';
        }
    });
}

function downloadReport() {
    fetch('/api/download-ats-report', {
        method: 'GET'
    }).then(response => response.blob()).then(blob => {
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'ats-analysis-report.pdf';
        a.click();
    });
}

// Setup expandable issue items
document.querySelectorAll('.issue-item').forEach(item => {
    item.addEventListener('click', () => {
        item.classList.toggle('expanded');
    });
});

// Copy keyword to clipboard
document.querySelectorAll('.keyword-tag').forEach(tag => {
    tag.style.cursor = 'pointer';
    tag.addEventListener('click', () => {
        const text = tag.textContent;
        navigator.clipboard.writeText(text).then(() => {
            const original = tag.textContent;
            tag.textContent = 'Copied!';
            setTimeout(() => {
                tag.textContent = original;
            }, 1500);
        });
    });
});

console.log('ATS analysis page loaded');
