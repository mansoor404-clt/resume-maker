/* Templates Page JavaScript */

let selectedFilters = {
    styles: [],
    layouts: [],
    industry: '',
    color: '',
    atsOnly: false
};

document.addEventListener('DOMContentLoaded', () => {
    setupFilters();
    setupTemplateCards();
    setupSorting();
});

function setupFilters() {
    // Style filters
    document.querySelectorAll('.filter-checkbox').forEach(checkbox => {
        checkbox.addEventListener('change', () => {
            const value = checkbox.value;
            if (checkbox.checked) {
                selectedFilters.styles.push(value);
            } else {
                selectedFilters.styles = selectedFilters.styles.filter(s => s !== value);
            }
            applyFilters();
        });
    });
    
    // Industry select
    const industrySelect = document.getElementById('industrySelect');
    if (industrySelect) {
        industrySelect.addEventListener('change', (e) => {
            selectedFilters.industry = e.target.value;
            applyFilters();
        });
    }
    
    // Color options
    document.querySelectorAll('.color-option').forEach(option => {
        option.addEventListener('click', () => {
            document.querySelectorAll('.color-option').forEach(o => o.classList.remove('active'));
            option.classList.add('active');
            selectedFilters.color = option.getAttribute('data-color');
            applyFilters();
        });
    });
    
    // ATS Filter
    const atsFilter = document.getElementById('atsFilter');
    if (atsFilter) {
        atsFilter.addEventListener('change', () => {
            selectedFilters.atsOnly = atsFilter.checked;
            applyFilters();
        });
    }
    
    // Reset filters
    document.querySelector('.reset-filters').addEventListener('click', () => {
        selectedFilters = { styles: [], layouts: [], industry: '', color: '', atsOnly: false };
        document.querySelectorAll('input[type="checkbox"]').forEach(c => c.checked = false);
        document.getElementById('industrySelect').value = '';
        document.querySelectorAll('.color-option').forEach(o => o.classList.remove('active'));
        applyFilters();
    });
}

function setupTemplateCards() {
    const useTemplateButtons = document.querySelectorAll('.use-template');
    useTemplateButtons.forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.preventDefault();
            const templateId = btn.closest('.template-card').getAttribute('data-template-id');
            selectTemplate(templateId);
        });
    });
}

function selectTemplate(templateId) {
    // Save template selection
    fetch('/api/select-template', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ templateId })
    }).then(response => {
        if (response.ok) {
            window.location.href = '/builder';
        }
    });
}

function setupSorting() {
    const sortSelect = document.getElementById('sortSelect');
    if (sortSelect) {
        sortSelect.addEventListener('change', (e) => {
            const sortBy = e.target.value;
            // Implement sorting logic
            console.log('Sorting by:', sortBy);
        });
    }
}

function applyFilters() {
    // Implement filter application logic
    const templateCards = document.querySelectorAll('.template-card');
    
    templateCards.forEach(card => {
        let shouldShow = true;
        
        // Apply filters
        if (selectedFilters.atsOnly) {
            const atsScore = card.getAttribute('data-ats-score');
            if (atsScore && atsScore < 90) {
                shouldShow = false;
            }
        }
        
        card.style.display = shouldShow ? 'block' : 'none';
    });
    
    // Fade animation
    templateCards.forEach(card => {
        if (card.style.display !== 'none') {
            card.style.animation = 'fadeIn 0.3s ease-out';
        }
    });
}

// View toggle
document.querySelectorAll('.view-btn').forEach(btn => {
    btn.addEventListener('click', (e) => {
        document.querySelectorAll('.view-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        
        const view = btn.getAttribute('data-view');
        const grid = document.getElementById('templatesGrid');
        
        if (view === 'list') {
            grid.style.gridTemplateColumns = '1fr';
        } else {
            grid.style.gridTemplateColumns = 'repeat(auto-fill, minmax(280px, 1fr))';
        }
    });
});

console.log('Templates page loaded');
