/* Resume Builder JavaScript */

let resumeData = {
    personal: {},
    summary: '',
    experience: [],
    education: [],
    skills: [],
    projects: []
};

let autoSaveTimeout;

document.addEventListener('DOMContentLoaded', () => {
    setupNavigation();
    setupFormInputs();
    setupSkillsInput();
    setupPreview();
    setupDownload();
    updateCompleteness();
});

function setupNavigation() {
    document.querySelectorAll('.nav-item').forEach(item => {
        item.addEventListener('click', (e) => {
            e.preventDefault();
            const section = item.getAttribute('data-section');
            goToSection(section);
        });
    });
}

function goToSection(section) {
    // Hide all sections
    document.querySelectorAll('.editor-section').forEach(s => s.classList.remove('active'));
    document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
    
    // Show selected section
    document.getElementById(section).classList.add('active');
    document.querySelector(`[data-section="${section}"]`).classList.add('active');
}

function setupFormInputs() {
    const fullNameInput = document.getElementById('fullName');
    const emailInput = document.getElementById('email');
    const phoneInput = document.getElementById('phone');
    const locationInput = document.getElementById('location');
    const websiteInput = document.getElementById('website');
    const summaryInput = document.getElementById('summary');
    
    // Personal information
    [fullNameInput, emailInput, phoneInput, locationInput, websiteInput].forEach(input => {
        if (input) {
            input.addEventListener('input', (e) => {
                const field = e.target.id;
                resumeData.personal[field] = e.target.value;
                autoSave();
                updatePreview();
            });
        }
    });
    
    // Summary
    if (summaryInput) {
        summaryInput.addEventListener('input', (e) => {
            resumeData.summary = e.target.value;
            updateCharCount(e.target.value.length);
            autoSave();
            updatePreview();
        });
    }
    
    // Add experience button
    const addExperienceBtn = document.getElementById('addExperienceBtn');
    if (addExperienceBtn) {
        addExperienceBtn.addEventListener('click', addExperienceField);
    }
    
    // Add education button
    const addEducationBtn = document.getElementById('addEducationBtn');
    if (addEducationBtn) {
        addEducationBtn.addEventListener('click', addEducationField);
    }
    
    // Add project button
    const addProjectBtn = document.getElementById('addProjectBtn');
    if (addProjectBtn) {
        addProjectBtn.addEventListener('click', addProjectField);
    }
}

function setupSkillsInput() {
    const skillInput = document.getElementById('skillInput');
    const skillsList = document.getElementById('skillsList');
    
    if (!skillInput) return;
    
    skillInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter' && skillInput.value.trim()) {
            e.preventDefault();
            addSkill(skillInput.value.trim());
            skillInput.value = '';
        }
    });
    
    function addSkill(skill) {
        if (!resumeData.skills.includes(skill)) {
            resumeData.skills.push(skill);
            
            const tag = document.createElement('span');
            tag.className = 'skill-badge';
            tag.innerHTML = `${skill} <button type="button" style="background:none;border:none;color:currentColor;cursor:pointer;margin-left:4px;">&times;</button>`;
            
            tag.querySelector('button').addEventListener('click', () => {
                resumeData.skills = resumeData.skills.filter(s => s !== skill);
                tag.remove();
                autoSave();
                updatePreview();
            });
            
            skillsList.appendChild(tag);
            autoSave();
            updatePreview();
        }
    }
}

function addExperienceField() {
    const list = document.getElementById('experienceList');
    const id = Date.now();
    
    const html = `
        <div class="experience-item" data-id="${id}">
            <div class="form-group">
                <label>Job Title</label>
                <input type="text" class="form-input job-title" placeholder="Software Engineer">
            </div>
            <div class="form-row">
                <div class="form-group">
                    <label>Company</label>
                    <input type="text" class="form-input company" placeholder="Company Name">
                </div>
                <div class="form-group">
                    <label>Location</label>
                    <input type="text" class="form-input exp-location" placeholder="City, Country">
                </div>
            </div>
            <div class="form-row">
                <div class="form-group">
                    <label>Start Date</label>
                    <input type="month" class="form-input start-date">
                </div>
                <div class="form-group">
                    <label>End Date</label>
                    <input type="month" class="form-input end-date">
                </div>
            </div>
            <div class="form-group">
                <label>Description</label>
                <textarea class="form-textarea exp-description" placeholder="Describe your responsibilities and achievements"></textarea>
            </div>
            <button type="button" class="btn btn-outline btn-small remove-experience" data-id="${id}">Remove</button>
        </div>
    `;
    
    list.insertAdjacentHTML('beforeend', html);
    
    // Setup inputs for this new experience
    const item = document.querySelector(`[data-id="${id}"]`);
    item.querySelectorAll('input, textarea').forEach(input => {
        input.addEventListener('input', (e) => {
            autoSave();
            updatePreview();
        });
    });
    
    item.querySelector('.remove-experience').addEventListener('click', () => {
        item.remove();
        autoSave();
    });
}

function addEducationField() {
    const list = document.getElementById('educationList');
    const id = Date.now();
    
    const html = `
        <div class="education-item" data-id="${id}">
            <div class="form-group">
                <label>Degree</label>
                <input type="text" class="form-input degree" placeholder="Bachelor of Science">
            </div>
            <div class="form-group">
                <label>Field of Study</label>
                <input type="text" class="form-input field" placeholder="Computer Science">
            </div>
            <div class="form-group">
                <label>School/University</label>
                <input type="text" class="form-input school" placeholder="University Name">
            </div>
            <div class="form-row">
                <div class="form-group">
                    <label>Graduation Year</label>
                    <input type="number" class="form-input grad-year" placeholder="2023">
                </div>
            </div>
            <button type="button" class="btn btn-outline btn-small remove-education" data-id="${id}">Remove</button>
        </div>
    `;
    
    list.insertAdjacentHTML('beforeend', html);
    
    const item = document.querySelector(`[data-id="${id}"]`);
    item.querySelectorAll('input, textarea').forEach(input => {
        input.addEventListener('input', (e) => {
            autoSave();
            updatePreview();
        });
    });
    
    item.querySelector('.remove-education').addEventListener('click', () => {
        item.remove();
        autoSave();
    });
}

function addProjectField() {
    const list = document.getElementById('projectsList');
    const id = Date.now();
    
    const html = `
        <div class="project-item" data-id="${id}">
            <div class="form-group">
                <label>Project Title</label>
                <input type="text" class="form-input proj-title" placeholder="Project Name">
            </div>
            <div class="form-group">
                <label>Description</label>
                <textarea class="form-textarea proj-description" placeholder="Describe the project"></textarea>
            </div>
            <div class="form-group">
                <label>Technologies Used</label>
                <input type="text" class="form-input proj-tech" placeholder="React, Node.js, MongoDB">
            </div>
            <button type="button" class="btn btn-outline btn-small remove-project" data-id="${id}">Remove</button>
        </div>
    `;
    
    list.insertAdjacentHTML('beforeend', html);
    
    const item = document.querySelector(`[data-id="${id}"]`);
    item.querySelectorAll('input, textarea').forEach(input => {
        input.addEventListener('input', (e) => {
            autoSave();
            updatePreview();
        });
    });
    
    item.querySelector('.remove-project').addEventListener('click', () => {
        item.remove();
        autoSave();
    });
}

function setupPreview() {
    const templateSelect = document.getElementById('templateSelect');
    if (templateSelect) {
        templateSelect.addEventListener('change', updatePreview);
    }
    
    // Preview button
    const previewBtn = document.getElementById('previewBtn');
    if (previewBtn) {
        previewBtn.addEventListener('click', () => {
            console.log('Preview button clicked');
            const previewSection = document.querySelector('.resume-preview');
            if (previewSection) {
                previewSection.style.display = previewSection.style.display === 'none' ? 'block' : 'none';
                previewBtn.textContent = previewSection.style.display === 'none' ? 'Show Preview' : 'Hide Preview';
            } else {
                // If no preview section, show alert
                alert('Preview panel: ' + JSON.stringify(resumeData, null, 2));
            }
        });
    }
}

function updatePreview() {
    const previewName = document.getElementById('previewName');
    const previewContact = document.getElementById('previewContact');
    const previewSummary = document.getElementById('previewSummary');
    
    if (previewName) previewName.textContent = resumeData.personal.fullName || 'Your Name';
    
    if (previewContact) {
        const contact = [resumeData.personal.email, resumeData.personal.phone, resumeData.personal.location]
            .filter(Boolean)
            .join(' • ');
        previewContact.textContent = contact || 'Email • Phone • Location';
    }
    
    if (previewSummary) {
        previewSummary.textContent = resumeData.summary || 'Your summary will appear here';
    }
}

function setupDownload() {
    const downloadBtn = document.getElementById('downloadBtn');
    if (downloadBtn) {
        downloadBtn.addEventListener('click', async () => {
            console.log('Download PDF clicked');
            downloadBtn.disabled = true;
            downloadBtn.textContent = 'Generating...';
            
            try {
                // First save the resume
                await fetch('/api/save-resume', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(resumeData)
                });
                
                // Then trigger download
                const response = await fetch('/api/download-resume', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(resumeData)
                });
                
                if (response.ok) {
                    // Create blob from response
                    const blob = await response.blob();
                    const url = window.URL.createObjectURL(blob);
                    const a = document.createElement('a');
                    a.href = url;
                    a.download = `${resumeData.personal.fullName || 'resume'}.pdf`;
                    document.body.appendChild(a);
                    a.click();
                    window.URL.revokeObjectURL(url);
                    document.body.removeChild(a);
                    alert('Resume downloaded successfully!');
                } else {
                    alert('Error generating PDF. Please try again.');
                }
            } catch (error) {
                console.error('Download error:', error);
                alert('Error downloading resume: ' + error.message);
            } finally {
                downloadBtn.disabled = false;
                downloadBtn.textContent = 'Download PDF';
            }
        });
    }
}

function updateCharCount(count) {
    const countSpan = document.getElementById('summaryCount');
    if (countSpan) countSpan.textContent = count;
}

function autoSave() {
    clearTimeout(autoSaveTimeout);
    autoSaveTimeout = setTimeout(() => {
        saveResume();
    }, 2000);
}

function saveResume() {
    const saveStatus = document.getElementById('saveStatus');
    if (saveStatus) {
        saveStatus.textContent = 'Saving...';
    }
    
    fetch('/api/save-resume', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(resumeData)
    }).then(response => {
        if (saveStatus) {
            saveStatus.textContent = 'Saved';
            setTimeout(() => {
                saveStatus.textContent = 'Saved';
            }, 2000);
        }
    });
}

function updateCompleteness() {
    const filled = Object.keys(resumeData.personal).filter(k => resumeData.personal[k]).length;
    const total = 5;
    const percentage = Math.round((filled / total) * 100);
    
    const completeFill = document.getElementById('completeFill');
    const completePercent = document.getElementById('completePercent');
    
    if (completeFill) completeFill.style.width = percentage + '%';
    if (completePercent) completePercent.textContent = percentage;
}

// Download PDF
const downloadBtn = document.getElementById('downloadBtn');
if (downloadBtn) {
    downloadBtn.addEventListener('click', () => {
        fetch('/api/download-resume', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(resumeData)
        }).then(response => response.blob()).then(blob => {
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = 'resume.pdf';
            a.click();
        });
    });
}

console.log('Builder page loaded');
