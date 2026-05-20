/* Onboarding Flow JavaScript */

let currentStep = 1;
const totalSteps = 7;
const formData = {};

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    console.log('Onboarding page initialized');
    setupStepNavigation();
    setupOptionSelection();
    setupSkillsInput();
    setupUploadArea();
    updateProgress();
    updateButtonStates();
    console.log('Onboarding setup complete');
});

function setupStepNavigation() {
    const prevBtn = document.getElementById('prevBtn');
    const nextBtn = document.getElementById('nextBtn');
    
    if (!prevBtn || !nextBtn) {
        console.error('Navigation buttons not found');
        return;
    }
    
    prevBtn.addEventListener('click', () => {
        console.log('Previous clicked, current step:', currentStep);
        if (currentStep > 1) {
            goToStep(currentStep - 1);
        }
    });
    
    nextBtn.addEventListener('click', () => {
        console.log('Next clicked, current step:', currentStep, 'Form data:', formData);
        if (validateCurrentStep()) {
            if (currentStep < totalSteps) {
                goToStep(currentStep + 1);
            } else {
                console.log('Submitting onboarding...');
                submitOnboarding();
            }
        } else {
            alert('Please select an option to continue');
        }
    });
}

function goToStep(step) {
    const currentCard = document.querySelector(`.step-card[data-step="${currentStep}"]`);
    const nextCard = document.querySelector(`.step-card[data-step="${step}"]`);
    
    currentCard.classList.remove('active');
    nextCard.classList.add('active');
    
    currentStep = step;
    updateProgress();
    updateButtonStates();
}

function updateProgress() {
    const progress = (currentStep / totalSteps) * 100;
    document.getElementById('progressFill').style.width = progress + '%';
    document.getElementById('currentStep').textContent = currentStep;
}

function updateButtonStates() {
    const prevBtn = document.getElementById('prevBtn');
    const nextBtn = document.getElementById('nextBtn');
    
    prevBtn.disabled = currentStep === 1;
    nextBtn.textContent = currentStep === totalSteps ? 'Complete' : 'Next';
}

function setupOptionSelection() {
    // Handle option cards (steps 1, 4, 6)
    document.querySelectorAll('.option-card').forEach(card => {
        card.addEventListener('click', () => {
            const step = card.closest('.step-card');
            const siblings = step.querySelectorAll('.option-card');
            
            siblings.forEach(s => s.classList.remove('active'));
            card.classList.add('active');
            
            const value = card.getAttribute('data-value') || card.getAttribute('data-style');
            const stepNum = step.getAttribute('data-step');
            formData[`step${stepNum}`] = value;
            
            console.log(`Step ${stepNum} selected:`, value, 'formData:', formData);
        });
    });
    
    // Handle style cards (step 5)
    document.querySelectorAll('.style-card').forEach(card => {
        card.addEventListener('click', () => {
            const step = card.closest('.step-card');
            const siblings = step.querySelectorAll('.style-card');
            
            siblings.forEach(s => s.classList.remove('active'));
            card.classList.add('active');
            
            const style = card.getAttribute('data-style');
            const stepNum = step.getAttribute('data-step');
            formData[`step${stepNum}`] = style;
            
            console.log(`Step ${stepNum} (Style) selected:`, style, 'formData:', formData);
        });
    });
    
    // Role selection (step 2)
    document.querySelectorAll('.role-item').forEach(item => {
        item.addEventListener('click', () => {
            console.log('Role item clicked:', item.getAttribute('data-role'));
            document.querySelectorAll('.role-item').forEach(r => r.classList.remove('active'));
            item.classList.add('active');
            
            const role = item.getAttribute('data-role');
            formData.role = role;
            formData.step2 = role;  // Also set step2 for validation
            
            console.log('Role selected:', role, 'formData:', formData);
        });
    });
}

function setupSkillsInput() {
    const skillInput = document.getElementById('skillInput');
    const skillsTags = document.getElementById('skillsTags');
    let skills = [];
    
    skillInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter' && skillInput.value.trim()) {
            e.preventDefault();
            addSkill(skillInput.value.trim());
            skillInput.value = '';
        }
    });
    
    function addSkill(skill) {
        if (skills.length < 5) {
            skills.push(skill);
            
            const tag = document.createElement('span');
            tag.className = 'skill-badge selected';
            tag.innerHTML = `${skill} <button type="button" style="background:none;border:none;color:white;cursor:pointer;font-weight:bold;">&times;</button>`;
            
            tag.querySelector('button').addEventListener('click', () => {
                skills = skills.filter(s => s !== skill);
                tag.remove();
            });
            
            skillsTags.appendChild(tag);
            formData.skills = skills;
        }
    }
    
    // Suggested skills
    document.querySelectorAll('.skill-badge:not(.selected)').forEach(badge => {
        badge.addEventListener('click', () => {
            addSkill(badge.textContent.trim());
        });
    });
}

function setupUploadArea() {
    const uploadArea = document.getElementById('uploadArea');
    const resumeFile = document.getElementById('resumeFile');
    
    if (!uploadArea) return;
    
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
        
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            processFile(files[0]);
        }
    });
    
    resumeFile.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            processFile(e.target.files[0]);
        }
    });
}

function processFile(file) {
    if (file.size > 10 * 1024 * 1024) {
        alert('File size exceeds 10MB limit');
        return;
    }
    
    const uploadArea = document.getElementById('uploadArea');
    const processingState = document.getElementById('processingState');
    
    uploadArea.style.display = 'none';
    processingState.style.display = 'block';
    
    // Simulate processing
    let progress = 0;
    const interval = setInterval(() => {
        progress += Math.random() * 30;
        if (progress >= 100) {
            progress = 100;
            clearInterval(interval);
        }
        document.getElementById('processingProgress').style.width = progress + '%';
    }, 500);
    
    formData.resumeFile = file;
}

function validateCurrentStep() {
    const step = currentStep;
    console.log(`Validating step ${step}, formData:`, formData);
    
    // Steps 1, 2, 4, 5, 6 require a selection
    if ([1, 2, 4, 5, 6].includes(step)) {
        const isValid = formData[`step${step}`] !== undefined;
        console.log(`Step ${step} validation:`, isValid);
        return isValid;
    }
    
    // Step 3 (Skills) can be optional or require at least one skill
    if (step === 3) {
        const hasSkills = formData.skills && formData.skills.length > 0;
        console.log(`Step 3 (Skills) validation:`, hasSkills);
        return true; // Allow passing without skills
    }
    
    // Step 7 (Upload) is always optional
    if (step === 7) {
        return true;
    }
    
    return true;
}

async function submitOnboarding() {
    try {
        console.log('Submitting onboarding with data:', formData);
        
        const response = await fetch('/api/onboarding', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(formData)
        });
        
        console.log('Onboarding response status:', response.status);
        const responseData = await response.json();
        console.log('Onboarding response data:', responseData);
        
        if (response.ok) {
            console.log('Onboarding saved, redirecting to templates...');
            window.location.href = '/templates';
        } else {
            alert(`Error saving onboarding data: ${responseData.error || 'Unknown error'}`);
        }
    } catch (error) {
        console.error('Submission error:', error);
        alert(`An error occurred: ${error.message}`);
    }
}
