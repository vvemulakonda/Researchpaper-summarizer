// Global variables
let uploadedDocuments = [];
const API_BASE_URL = 'http://localhost:5001';

// DOM elements
const uploadArea = document.getElementById('uploadArea');
const fileInput = document.getElementById('fileInput');
const uploadBtn = document.getElementById('uploadBtn');
const uploadProgress = document.getElementById('uploadProgress');
const progressFill = document.getElementById('progressFill');
const progressText = document.getElementById('progressText');
const questionInput = document.getElementById('questionInput');
const askBtn = document.getElementById('askBtn');
const resultsSection = document.getElementById('resultsSection');
const answerContainer = document.getElementById('answerContainer');
const citationsContainer = document.getElementById('citationsContainer');
const citationsList = document.getElementById('citationsList');
const documentsSection = document.getElementById('documentsSection');
const documentsList = document.getElementById('documentsList');
const relatedModal = document.getElementById('relatedModal');
const closeModal = document.getElementById('closeModal');
const relatedPapersContent = document.getElementById('relatedPapersContent');

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    console.log('DOM loaded, initializing...');
    console.log('Upload area:', uploadArea);
    console.log('File input:', fileInput);
    console.log('Upload button:', uploadBtn);
    
    // Additional debugging
    if (fileInput) {
        console.log('File input found and accessible');
        console.log('File input accept:', fileInput.accept);
        console.log('File input multiple:', fileInput.multiple);
    } else {
        console.error('File input not found!');
    }
    
    if (uploadBtn) {
        console.log('Upload button found and accessible');
    } else {
        console.error('Upload button not found!');
    }
    
    initializeEventListeners();
    loadDocuments();
});

// Initialize event listeners
function initializeEventListeners() {
    // File upload events - Simplified approach
    uploadBtn.addEventListener('click', function(e) {
        e.preventDefault();
        e.stopPropagation();
        console.log('Upload button clicked');
        
        // Try multiple approaches to trigger file input
        try {
            fileInput.click();
            console.log('File input click triggered successfully');
        } catch (error) {
            console.error('Error triggering file input:', error);
            // Fallback: create a temporary file input
            const tempInput = document.createElement('input');
            tempInput.type = 'file';
            tempInput.accept = '.pdf';
            tempInput.multiple = true;
            tempInput.style.display = 'none';
            document.body.appendChild(tempInput);
            
            tempInput.addEventListener('change', function(e) {
                handleFileSelect(e);
                document.body.removeChild(tempInput);
            });
            
            tempInput.click();
        }
    });
    
    uploadArea.addEventListener('click', function(e) {
        e.preventDefault();
        e.stopPropagation();
        console.log('Upload area clicked');
        fileInput.click();
    });
    
    uploadArea.addEventListener('dragover', handleDragOver);
    uploadArea.addEventListener('dragleave', handleDragLeave);
    uploadArea.addEventListener('drop', handleDrop);
    
    fileInput.addEventListener('change', function(e) {
        console.log('File input change event triggered');
        console.log('Files selected:', e.target.files);
        console.log('Number of files:', e.target.files.length);
        if (e.target.files.length > 0) {
            console.log('First file:', e.target.files[0].name, e.target.files[0].type, e.target.files[0].size);
        }
        handleFileSelect(e);
    });
    
    // Verify file input is properly configured
    console.log('File input accept attribute:', fileInput.accept);
    console.log('File input multiple attribute:', fileInput.multiple);
    
    // Question asking events
    askBtn.addEventListener('click', askQuestion);
    questionInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            askQuestion();
        }
    });
    
    // Modal events
    closeModal.addEventListener('click', () => {
        relatedModal.style.display = 'none';
    });
    
    window.addEventListener('click', (e) => {
        if (e.target === relatedModal) {
            relatedModal.style.display = 'none';
        }
    });
}

// Drag and drop handlers
function handleDragOver(e) {
    e.preventDefault();
    uploadArea.classList.add('dragover');
}

function handleDragLeave(e) {
    e.preventDefault();
    uploadArea.classList.remove('dragover');
}

function handleDrop(e) {
    e.preventDefault();
    uploadArea.classList.remove('dragover');
    const files = e.dataTransfer.files;
    handleFiles(files);
}

function handleFileSelect(e) {
    const files = e.target.files;
    console.log('handleFileSelect called with files:', files);
    handleFiles(files);
}

// Handle file uploads
async function handleFiles(files) {
    console.log('handleFiles called with:', files);
    const pdfFiles = Array.from(files).filter(file => file.type === 'application/pdf');
    console.log('Filtered PDF files:', pdfFiles);
    
    if (pdfFiles.length === 0) {
        showMessage('Please select PDF files only.', 'error');
        return;
    }
    
    showUploadProgress();
    
    for (let i = 0; i < pdfFiles.length; i++) {
        const file = pdfFiles[i];
        const progress = ((i + 1) / pdfFiles.length) * 100;
        
        try {
            await uploadFile(file, progress);
            updateProgress(progress, `Processing ${file.name}...`);
        } catch (error) {
            console.error('Upload error:', error);
            showMessage(`Error uploading ${file.name}: ${error.message}`, 'error');
        }
    }
    
    hideUploadProgress();
    showMessage('Files uploaded successfully!', 'success');
    loadDocuments();
    
    // Reset file input to allow selecting the same file again
    fileInput.value = '';
}

// Upload single file
async function uploadFile(file, progress) {
    const formData = new FormData();
    formData.append('file', file);
    
    console.log('Uploading file:', file.name, 'to:', `${API_BASE_URL}/upload`);
    
    try {
        const response = await fetch(`${API_BASE_URL}/upload`, {
            method: 'POST',
            body: formData
        });
        
        console.log('Upload response status:', response.status);
        
        if (!response.ok) {
            let errorMessage = 'Upload failed';
            try {
                const errorText = await response.text();
                console.error('Upload error response:', errorText);
                let errorData;
                try {
                    errorData = JSON.parse(errorText);
                    errorMessage = errorData.error || errorMessage;
                } catch (e) {
                    errorMessage = errorText || `HTTP ${response.status}: ${response.statusText}`;
                }
            } catch (e) {
                errorMessage = `HTTP ${response.status}: ${response.statusText}`;
            }
            throw new Error(errorMessage);
        }
        
        const result = await response.json();
        console.log('Upload success:', result);
        return result;
    } catch (error) {
        console.error('Upload fetch error:', error);
        throw error;
    }
}

// Show/hide upload progress
function showUploadProgress() {
    uploadProgress.style.display = 'block';
    uploadArea.style.display = 'none';
}

function hideUploadProgress() {
    uploadProgress.style.display = 'none';
    uploadArea.style.display = 'block';
    updateProgress(0, '');
}

function updateProgress(percentage, text) {
    progressFill.style.width = `${percentage}%`;
    progressText.textContent = text;
}

// Ask question functionality
async function askQuestion() {
    const question = questionInput.value.trim();
    
    if (!question) {
        showMessage('Please enter a question.', 'error');
        return;
    }
    
    if (uploadedDocuments.length === 0) {
        showMessage('Please upload some documents first.', 'error');
        return;
    }
    
    // Show loading state
    askBtn.disabled = true;
    askBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Processing...';
    resultsSection.style.display = 'block';
    answerContainer.innerHTML = `
        <div class="loading-spinner">
            <i class="fas fa-spinner fa-spin"></i>
            <p>Generating answer...</p>
        </div>
    `;
    
    try {
        const response = await fetch(`${API_BASE_URL}/ask`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ question })
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || 'Failed to get answer');
        }
        
        const result = await response.json();
        displayAnswer(result);
        
    } catch (error) {
        console.error('Error asking question:', error);
        answerContainer.innerHTML = `
            <div class="message error">
                <i class="fas fa-exclamation-triangle"></i>
                Error: ${error.message}
            </div>
        `;
    } finally {
        askBtn.disabled = false;
        askBtn.innerHTML = '<i class="fas fa-search"></i> Ask Question';
    }
}

// Display answer and citations
function displayAnswer(result) {
    // Display answer
    answerContainer.innerHTML = `
        <div class="answer-content">
            <p>${result.answer}</p>
        </div>
    `;
    
    // Display citations
    if (result.citations && result.citations.length > 0) {
        citationsContainer.style.display = 'block';
        citationsList.innerHTML = '';
        
        result.citations.forEach((citation, index) => {
            const citationElement = document.createElement('div');
            citationElement.className = 'citation-item';
            citationElement.innerHTML = `
                <div class="citation-text">${citation.chunk}</div>
                <div class="citation-source">
                    <strong>Source ${index + 1}:</strong> ${citation.citation}
                </div>
            `;
            citationsList.appendChild(citationElement);
        });
    } else {
        citationsContainer.style.display = 'none';
    }
    
    resultsSection.classList.add('fade-in');
}

// Load and display documents
async function loadDocuments() {
    try {
        const response = await fetch(`${API_BASE_URL}/documents`);
        
        if (!response.ok) {
            throw new Error('Failed to load documents');
        }
        
        const result = await response.json();
        uploadedDocuments = result.documents || [];
        displayDocuments();
        
    } catch (error) {
        console.error('Error loading documents:', error);
    }
}

// Display documents list
function displayDocuments() {
    if (uploadedDocuments.length === 0) {
        documentsSection.style.display = 'none';
        return;
    }
    
    documentsSection.style.display = 'block';
    documentsList.innerHTML = '';
    
            uploadedDocuments.forEach(doc => {
            const docElement = document.createElement('div');
            docElement.className = 'document-item';
            docElement.innerHTML = `
                <div class="document-title">${doc.filename}</div>
                <div class="document-meta">
                    Chunks: ${doc.chunks_count} | 
                    ${doc.metadata?.author || 'Unknown Author'} | 
                    ${doc.metadata?.title || 'Unknown Title'}
                </div>
                <div class="document-actions">
                    <button class="action-btn" onclick="findRelatedPapers('${doc.doc_id}')">
                        <i class="fas fa-link"></i> Related Papers
                    </button>
                    <button class="action-btn delete-btn" onclick="deleteDocument('${doc.doc_id}', '${doc.filename}')">
                        <i class="fas fa-trash"></i> Delete
                    </button>
                </div>
            `;
            documentsList.appendChild(docElement);
        });
}

// Find related papers
async function findRelatedPapers(docId) {
    try {
        const response = await fetch(`${API_BASE_URL}/related/${docId}`);
        
        if (!response.ok) {
            throw new Error('Failed to find related papers');
        }
        
        const result = await response.json();
        displayRelatedPapers(result.related_papers);
        
    } catch (error) {
        console.error('Error finding related papers:', error);
        showMessage('Error finding related papers.', 'error');
    }
}

// Delete document
async function deleteDocument(docId, filename) {
    if (!confirm(`Are you sure you want to delete "${filename}"? This action cannot be undone.`)) {
        return;
    }
    
    try {
        console.log(`Attempting to delete document: ${docId} (${filename})`);
        const response = await fetch(`${API_BASE_URL}/delete/${docId}`, {
            method: 'DELETE',
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        console.log('Delete response status:', response.status);
        
        if (!response.ok) {
            let errorMessage = 'Failed to delete document';
            try {
                const errorData = await response.json();
                errorMessage = errorData.error || errorMessage;
            } catch (e) {
                errorMessage = `HTTP ${response.status}: ${response.statusText}`;
            }
            throw new Error(errorMessage);
        }
        
        const result = await response.json();
        console.log('Delete success:', result);
        showMessage(`Document "${filename}" deleted successfully.`, 'success');
        
        // Reload documents list
        loadDocuments();
        
    } catch (error) {
        console.error('Error deleting document:', error);
        showMessage(`Error deleting document: ${error.message}`, 'error');
    }
}

// Display related papers in modal
function displayRelatedPapers(relatedPapers) {
    if (!relatedPapers || relatedPapers.length === 0) {
        relatedPapersContent.innerHTML = '<p>No related papers found.</p>';
    } else {
        let html = '<div class="related-papers-list">';
        relatedPapers.forEach((paper, index) => {
            html += `
                <div class="related-paper-item">
                    <h4>${paper.metadata?.title || 'Unknown Title'}</h4>
                    <p><strong>Author:</strong> ${paper.metadata?.author || 'Unknown Author'}</p>
                    <p><strong>Similarity:</strong> ${(paper.similarity * 100).toFixed(1)}%</p>
                    ${paper.metadata?.abstract ? `<p><strong>Abstract:</strong> ${paper.metadata.abstract}</p>` : ''}
                </div>
            `;
        });
        html += '</div>';
        relatedPapersContent.innerHTML = html;
    }
    
    relatedModal.style.display = 'block';
}

// Utility functions
function showMessage(message, type = 'info') {
    // Create message element
    const messageElement = document.createElement('div');
    messageElement.className = `message ${type}`;
    messageElement.innerHTML = `
        <i class="fas fa-${type === 'success' ? 'check-circle' : type === 'error' ? 'exclamation-triangle' : 'info-circle'}"></i>
        ${message}
    `;
    
    // Insert at the top of the main content
    const mainContent = document.querySelector('.main-content');
    mainContent.insertBefore(messageElement, mainContent.firstChild);
    
    // Remove message after 5 seconds
    setTimeout(() => {
        messageElement.remove();
    }, 5000);
}

// Health check on page load
async function checkServerHealth() {
    try {
        const response = await fetch(`${API_BASE_URL}/health`);
        if (!response.ok) {
            showMessage('Server is not responding. Please check if the backend is running.', 'error');
        }
    } catch (error) {
        showMessage('Cannot connect to server. Please ensure the backend is running on localhost:5001', 'error');
    }
}

// Check server health when page loads
document.addEventListener('DOMContentLoaded', function() {
    console.log('Page loaded, checking server health...');
    checkServerHealth();
}); 