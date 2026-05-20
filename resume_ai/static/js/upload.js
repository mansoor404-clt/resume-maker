/* Upload OCR Page JavaScript */

let uploadedFile = null;
let extractedData = null;

document.addEventListener('DOMContentLoaded', () => {
    setupUploadArea();
    setupReviewTabs();
});

function setupUploadArea() {
    const uploadArea = document.getElementById('uploadArea');
    const resumeFile = document.getElementById('resumeFile');
    const browseBtn = document.getElementById('browseBtn');
    
    if (browseBtn) {
        browseBtn.addEventListener('click', (e) => {
            e.preventDefault();
            resumeFile.click();
        });
    }
    
    if (uploadArea) {
        uploadArea.addEventListener('click', () => resumeFile.click());
        
        uploadArea.addEventListener('dragover', (e) => {
            e.preventDefault();
            uploadArea.classList.add('dragover');
        });
        
        uploadArea.addEventListener('dragleave', () => {
            uploadArea.classList.remove('dragover');
        });
        
        uploadArea.addEventListener('drop', (e) => {
            e.preventDefault();
            uploadArea.classList.remove('dragover');
            
            if (e.dataTransfer.files.length > 0) {
                handleFile(e.dataTransfer.files[0]);
            }
        });
    }
    
    if (resumeFile) {
        resumeFile.addEventListener('change', (e) => {
            if (e.target.files.length > 0) {
                handleFile(e.target.files[0]);
            }
        });
    }
}

function handleFile(file) {
    // Validate file
    const validTypes = ['application/pdf', 'image/jpeg', 'image/png', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'];
    
    if (!validTypes.includes(file.type)) {
        alert('Invalid file type. Please upload PDF, PNG, JPG, or DOCX.');
        return;
    }
    
    if (file.size > 10 * 1024 * 1024) {
        alert('File size exceeds 10MB limit.');
        return;
    }
    
    uploadedFile = file;
    processResume(file);
}

async function processResume(file) {
    const uploadArea = document.getElementById('uploadArea');
    const processingState = document.getElementById('processingState');
    const reviewSection = document.getElementById('reviewSection');
    const confidenceSection = document.getElementById('confidenceSection');
    const proceedBtn = document.getElementById('proceedBtn');
    
    uploadArea.style.display = 'none';
    processingState.style.display = 'block';
    
    // Simulate OCR processing
    let progress = 0;
    const interval = setInterval(() => {
        progress += Math.random() * 25;
        if (progress >= 100) {
            progress = 100;
            clearInterval(interval);
        }
        const progressFill = processingState.querySelector('.progress-fill');
        if (progressFill) {
            progressFill.style.width = progress + '%';
        }
    }, 400);
    
    // Send to backend for OCR
    try {
        const formData = new FormData();
        formData.append('file', file);
        
        const response = await fetch('/api/ocr-scan', {
            method: 'POST',
            body: formData
        });
        
        if (response.ok) {
            extractedData = await response.json();
            
            processingState.style.display = 'none';
            reviewSection.style.display = 'block';
            confidenceSection.style.display = 'block';
            proceedBtn.classList.add('show');
            
            populateReviewData(extractedData);
        }
    } catch (error) {
        console.error('OCR Error:', error);
        alert('Error processing resume. Please try again.');
        uploadArea.style.display = 'block';
        processingState.style.display = 'none';
    }
}

function populateReviewData(data) {
    // Populate personal info
    if (data.personalInfo) {
        const pi = data.personalInfo;
        if (document.getElementById('reviewName')) document.getElementById('reviewName').value = pi.name || '';
        if (document.getElementById('reviewEmail')) document.getElementById('reviewEmail').value = pi.email || '';
        if (document.getElementById('reviewPhone')) document.getElementById('reviewPhone').value = pi.phone || '';
        if (document.getElementById('reviewLocation')) document.getElementById('reviewLocation').value = pi.location || '';
        if (document.getElementById('reviewWebsite')) document.getElementById('reviewWebsite').value = pi.website || '';
    }
    
    // Populate summary
    if (data.summary && document.getElementById('reviewSummary')) {
        document.getElementById('reviewSummary').value = data.summary;
    }
    
    // Populate skills
    if (data.skills && document.getElementById('skillsReview')) {
        const skillsContainer = document.getElementById('skillsReview');
        data.skills.forEach(skill => {
            const badge = document.createElement('span');
            badge.className = 'skill-badge';
            badge.innerHTML = `${skill} <button type="button">&times;</button>`;
            badge.querySelector('button').addEventListener('click', () => badge.remove());
            skillsContainer.appendChild(badge);
        });
    }
}

function setupReviewTabs() {
    document.querySelectorAll('.review-tab').forEach(tab => {
        tab.addEventListener('click', () => {
            const tabName = tab.getAttribute('data-tab');
            
            // Hide all tabs
            document.querySelectorAll('.review-tab').forEach(t => t.classList.remove('active'));
            document.querySelectorAll('.review-tab-content').forEach(c => c.classList.remove('active'));
            
            // Show selected tab
            tab.classList.add('active');
            document.querySelector(`.review-tab-content[data-tab="${tabName}"]`).classList.add('active');
        });
    });
}

// Proceed to builder
const proceedBtn = document.getElementById('proceedBtn');
if (proceedBtn) {
    proceedBtn.addEventListener('click', () => {
        // Save extracted data and go to builder
        fetch('/api/save-extracted-resume', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(extractedData)
        }).then(response => {
            if (response.ok) {
                window.location.href = '/builder';
            }
        });
    });
}

// Upload again button
const uploadAgainBtn = document.getElementById('uploadAgainBtn');
if (uploadAgainBtn) {
    uploadAgainBtn.addEventListener('click', () => {
        location.reload();
    });
}

// Cancel button
const cancelBtn = document.getElementById('cancelBtn');
if (cancelBtn) {
    cancelBtn.addEventListener('click', () => {
        window.location.href = '/dashboard';
    });
}

console.log('Upload page loaded');
