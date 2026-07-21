/**
 * AI Skill Gap Analyzer - Client Interactivity
 */

document.addEventListener('DOMContentLoaded', () => {
    initDragAndDrop();
    initFormLoading();
});

// Current active input mode: 'text' or 'file'
let currentMode = 'text';

/**
 * Handles switching between typing skills and uploading a PDF resume.
 */
window.switchInputMode = function(mode) {
    if (mode === currentMode) return;
    
    currentMode = mode;
    
    const textBtn = document.getElementById('toggle-text');
    const fileBtn = document.getElementById('toggle-file');
    const textSection = document.getElementById('text-input-section');
    const fileSection = document.getElementById('file-input-section');
    
    const textInput = document.getElementById('skills_text');
    const fileInput = document.getElementById('resume_file');
    
    if (mode === 'text') {
        textBtn.classList.add('active');
        fileBtn.classList.remove('active');
        textSection.classList.remove('hidden');
        fileSection.classList.add('hidden');
        
        // Make fields required/optional appropriately
        textInput.setAttribute('required', 'required');
        fileInput.removeAttribute('required');
        
        // Clear file input
        fileInput.value = '';
        document.getElementById('file-name-display').innerText = 'No file selected';
    } else {
        fileBtn.classList.add('active');
        textBtn.classList.remove('active');
        fileSection.classList.remove('hidden');
        textSection.classList.add('hidden');
        
        // Make fields required/optional appropriately
        fileInput.setAttribute('required', 'required');
        textInput.removeAttribute('required');
        
        // Clear text input
        textInput.value = '';
    }
};

/**
 * Sets up drag-and-drop file upload zone handlers.
 */
function initDragAndDrop() {
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('resume_file');
    const fileNameDisplay = document.getElementById('file-name-display');

    if (!dropZone || !fileInput) return;

    // Trigger file selection window when clicking the drop area
    dropZone.addEventListener('click', () => {
        fileInput.click();
    });

    // Update text on manual file selection
    fileInput.addEventListener('change', (e) => {
        handleFileSelection(e.target.files);
    });

    // Prevent default drag behaviors
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, preventDefaults, false);
        document.body.addEventListener(eventName, preventDefaults, false);
    });

    // Toggle highlight classes on drag
    ['dragenter', 'dragover'].forEach(eventName => {
        dropZone.addEventListener(eventName, () => {
            dropZone.classList.add('drag-over');
        }, false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, () => {
            dropZone.classList.remove('drag-over');
        }, false);
    });

    // Handle dropped files
    dropZone.addEventListener('drop', (e) => {
        const dt = e.dataTransfer;
        const files = dt.files;
        handleFileSelection(files);
    });

    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }

    function handleFileSelection(files) {
        if (files.length === 0) return;
        
        const file = files[0];
        
        // Verify file is a PDF
        if (file.type !== 'application/pdf' && !file.name.endsWith('.pdf')) {
            alert('Unsupported file format. Please upload a PDF resume.');
            fileInput.value = '';
            fileNameDisplay.innerText = 'No file selected';
            return;
        }

        // Limit size to 5MB
        if (file.size > 5 * 1024 * 1024) {
            alert('File exceeds 5MB limit. Please upload a smaller PDF file.');
            fileInput.value = '';
            fileNameDisplay.innerText = 'No file selected';
            return;
        }

        // Sync with hidden input
        // Dropped files are assigned using DataTransfer API since input.files is read-only
        const dataTransfer = new DataTransfer();
        dataTransfer.items.add(file);
        fileInput.files = dataTransfer.files;
        
        fileNameDisplay.innerText = `${file.name} (${(file.size / 1024).toFixed(1)} KB)`;
    }
}

/**
 * Displays the loader overlay when the analysis is running.
 */
function initFormLoading() {
    const form = document.getElementById('analyzer-form');
    const loadingOverlay = document.getElementById('loading-overlay');
    const skillsText = document.getElementById('skills_text');
    const resumeFile = document.getElementById('resume_file');
    const jobRole = document.getElementById('job_role');

    if (!form || !loadingOverlay) return;

    form.addEventListener('submit', (e) => {
        // Validate inputs before showing loader
        if (currentMode === 'text' && !skillsText.value.trim()) {
            e.preventDefault();
            alert('Please type in your skills or experience first.');
            return;
        }
        
        if (currentMode === 'file' && (!resumeFile.files || resumeFile.files.length === 0)) {
            e.preventDefault();
            alert('Please select or drop a PDF resume first.');
            return;
        }

        if (!jobRole.value) {
            e.preventDefault();
            alert('Please select a target job role.');
            return;
        }

        // Show glassmorphic loading animation overlay
        loadingOverlay.classList.remove('hidden');
    });
}
