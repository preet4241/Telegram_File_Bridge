const API_BASE = '/api';

// Store active uploads
let activeUploads = {};

// Tab Navigation
document.querySelectorAll('.tab-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        const tabName = btn.dataset.tab;
        
        document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
        document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
        
        btn.classList.add('active');
        document.getElementById(tabName).classList.add('active');
        
        if (tabName === 'files') loadFiles();
        if (tabName === 'telegram') loadTelegramQueue();
        if (tabName === 'stats') loadStats();
    });
});

// Upload Functionality
const uploadArea = document.getElementById('uploadArea');
const fileInput = document.getElementById('fileInput');

uploadArea.addEventListener('click', () => fileInput.click());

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
    handleFiles(e.dataTransfer.files);
});

fileInput.addEventListener('change', (e) => {
    handleFiles(e.target.files);
});

// Secret Key Validation
const secretKeyInput = document.getElementById('secretKey');
const keyStatus = document.getElementById('keyStatus');

secretKeyInput.addEventListener('input', async (e) => {
    const value = e.target.value;
    e.target.value = value.replace(/[^0-9]/g, '');
    
    if (e.target.value.length === 12) {
        try {
            const response = await fetch(`${API_BASE}/validate-key`, {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({secret_key: e.target.value})
            });
            const data = await response.json();
            
            if (data.valid) {
                keyStatus.textContent = '✓ Valid';
                keyStatus.className = 'key-status valid';
            } else {
                keyStatus.textContent = '❌ Invalid';
                keyStatus.className = 'key-status invalid';
            }
        } catch (err) {
            keyStatus.textContent = '⚠️ Error';
            keyStatus.className = 'key-status';
        }
    } else if (e.target.value.length > 0) {
        keyStatus.textContent = `${e.target.value.length}/12`;
        keyStatus.className = 'key-status';
    } else {
        keyStatus.textContent = '';
        keyStatus.className = 'key-status';
    }
});

// Get file extension
function getFileExtension(filename) {
    return filename.split('.').pop().toUpperCase().slice(0, 3);
}

// Format file size
function formatFileSize(bytes) {
    const units = ['B', 'KB', 'MB', 'GB'];
    let size = bytes;
    let unitIndex = 0;
    
    while (size >= 1024 && unitIndex < units.length - 1) {
        size /= 1024;
        unitIndex++;
    }
    
    return size.toFixed(2) + ' ' + units[unitIndex];
}

function handleFiles(files) {
    const secretKey = document.getElementById('secretKey').value;
    
    if (secretKey.length !== 12) {
        const statusMsg = document.getElementById('uploadStatus');
        statusMsg.className = 'status-message error';
        statusMsg.textContent = '✗ Please enter a valid 12-digit secret key first';
        return;
    }
    
    Array.from(files).forEach(file => uploadFile(file, secretKey));
}

function uploadFile(file, secretKey) {
    const fileId = `file_${Date.now()}_${Math.random()}`;
    const formData = new FormData();
    formData.append('file', file);
    formData.append('secret_key', secretKey);
    
    const uploadQueue = document.getElementById('uploadQueue');
    
    // Create upload item
    const uploadItem = document.createElement('div');
    uploadItem.className = 'upload-item';
    uploadItem.id = fileId;
    uploadItem.innerHTML = `
        <div class="upload-item-header">
            <div class="file-icon">${getFileExtension(file.name)}</div>
            <div class="upload-item-info">
                <div class="upload-item-name">${file.name}</div>
                <div class="upload-item-size">${formatFileSize(file.size)}</div>
            </div>
        </div>
        <div class="upload-progress-wrapper">
            <div class="upload-progress-bar" id="progress_${fileId}"></div>
        </div>
        <div class="upload-progress-text" id="progressText_${fileId}">0%</div>
    `;
    
    uploadQueue.appendChild(uploadItem);
    
    const xhr = new XMLHttpRequest();
    
    xhr.upload.addEventListener('progress', (e) => {
        if (e.lengthComputable) {
            const percentComplete = (e.loaded / e.total) * 100;
            const progressBar = document.getElementById(`progress_${fileId}`);
            const progressText = document.getElementById(`progressText_${fileId}`);
            if (progressBar) progressBar.style.width = percentComplete + '%';
            if (progressText) progressText.textContent = Math.round(percentComplete) + '%';
        }
    });
    
    xhr.addEventListener('load', () => {
        const progressBar = document.getElementById(`progress_${fileId}`);
        const progressText = document.getElementById(`progressText_${fileId}`);
        
        if (progressBar) progressBar.style.width = '100%';
        if (progressText) progressText.textContent = '100%';
        
        if (xhr.status === 200) {
            const response = JSON.parse(xhr.responseText);
            const item = document.getElementById(fileId);
            if (item) {
                item.classList.add('completed');
                // Update progress text to show status
                setTimeout(() => {
                    item.innerHTML = `
                        <div class="upload-item-header">
                            <div class="file-icon">✓</div>
                            <div class="upload-item-info">
                                <div class="upload-item-name">${file.name}</div>
                                <div class="upload-item-size">Uploading to Telegram...</div>
                            </div>
                        </div>
                    `;
                }, 500);
            }
            loadFiles();
        } else {
            const response = JSON.parse(xhr.responseText);
            const item = document.getElementById(fileId);
            if (item) {
                item.innerHTML = `
                    <div class="upload-item-header" style="color: #dc3545;">
                        <div class="file-icon">✗</div>
                        <div class="upload-item-info">
                            <div class="upload-item-name">${file.name}</div>
                            <div class="upload-item-size">Error: ${response.error}</div>
                        </div>
                    </div>
                `;
            }
        }
    });
    
    xhr.addEventListener('error', () => {
        const item = document.getElementById(fileId);
        if (item) {
            item.innerHTML = `
                <div class="upload-item-header" style="color: #dc3545;">
                    <div class="file-icon">✗</div>
                    <div class="upload-item-info">
                        <div class="upload-item-name">${file.name}</div>
                        <div class="upload-item-size">Upload failed</div>
                    </div>
                </div>
            `;
        }
    });
    
    xhr.open('POST', `${API_BASE}/upload`);
    xhr.send(formData);
}

// Load Files
function loadFiles() {
    fetch(`${API_BASE}/files`)
        .then(r => r.json())
        .then(data => {
            const filesList = document.getElementById('filesList');
            
            if (data.files.length === 0) {
                filesList.innerHTML = '<p style="text-align: center; color: #999; padding: 20px;">No files uploaded yet</p>';
                return;
            }
            
            filesList.innerHTML = data.files.map(file => `
                <div class="file-item">
                    <div class="file-info">
                        <h3>${file.original_name}</h3>
                        <div class="file-meta">
                            <span>📊 ${formatFileSize(file.size)}</span>
                            <span>📅 ${new Date(file.upload_time).toLocaleDateString()}</span>
                            <span class="telegram-badge ${file.telegram_status}">
                                ${file.telegram_status === 'pending' ? '⏳ Uploading...' : '✓ On Telegram'}
                            </span>
                        </div>
                    </div>
                    <div class="file-actions">
                        <button class="btn-small btn-delete" onclick="deleteFile('${file.id}')">
                            🗑️ Delete
                        </button>
                    </div>
                </div>
            `).join('');
        });
}

// Auto-refresh files
setInterval(loadFiles, 2000);

// Load Telegram Queue
function loadTelegramQueue() {
    fetch(`${API_BASE}/files`)
        .then(r => r.json())
        .then(data => {
            const queue = document.getElementById('telegramQueue');
            const pending = data.files.filter(f => f.telegram_status === 'pending');
            const uploaded = data.files.filter(f => f.telegram_status === 'uploaded');
            
            let html = '';
            
            if (uploaded.length > 0) {
                html += '<div style="margin-bottom: 20px;"><h3 style="color: #28a745; margin-bottom: 10px;">✓ Uploaded to Telegram</h3>';
                html += uploaded.map(f => `
                    <div class="queue-item completed">
                        <strong>📱 ${f.original_name}</strong>
                        <p>✅ Successfully uploaded to Telegram</p>
                    </div>
                `).join('');
                html += '</div>';
            }
            
            if (pending.length > 0) {
                html += '<div><h3 style="color: #ffc107; margin-bottom: 10px;">⏳ Processing (within 2 seconds)</h3>';
                html += pending.map(f => `
                    <div class="queue-item">
                        <strong>🚀 ${f.original_name}</strong>
                        <p>${formatFileSize(f.size)} • Processing...</p>
                    </div>
                `).join('');
                html += '</div>';
            }
            
            if (pending.length === 0 && uploaded.length === 0) {
                html = '<p style="text-align: center; color: #999; padding: 20px;">No files in queue</p>';
            }
            
            queue.innerHTML = html;
        });
}

// Auto-refresh Telegram queue
setInterval(() => {
    const telegramTab = document.getElementById('telegram');
    if (telegramTab && telegramTab.classList.contains('active')) {
        loadTelegramQueue();
    }
}, 1000);

// Load Stats
function loadStats() {
    fetch(`${API_BASE}/stats`)
        .then(r => r.json())
        .then(data => {
            document.getElementById('statTotalFiles').textContent = data.total_files;
            document.getElementById('statTotalSize').textContent = formatFileSize(data.total_size);
            document.getElementById('statPending').textContent = data.telegram_pending;
            document.getElementById('statTelegram').textContent = data.telegram_uploaded;
        });
}

// Auto-refresh stats
setInterval(loadStats, 2000);

function deleteFile(fileId) {
    if (confirm('Delete this file?')) {
        fetch(`${API_BASE}/file/${fileId}/delete`, { method: 'DELETE' })
            .then(r => r.json())
            .then(data => {
                if (data.success) {
                    loadFiles();
                }
            });
    }
}

document.getElementById('refreshBtn').addEventListener('click', loadFiles);

// Load initial data
loadFiles();
loadStats();
