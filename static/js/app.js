const fileUpload = document.getElementById('file-upload');
const uploadStatus = document.getElementById('upload-status');
const docList = document.getElementById('doc-list');
const currentDocTitle = document.getElementById('current-doc-title');
const chatMessages = document.getElementById('chat-messages');
const chatForm = document.getElementById('chat-form');
const chatInput = document.getElementById('chat-input');

let hasDocument = false;

fileUpload.addEventListener('change', async (e) => {
    const file = e.target.files[0];
    if (!file) return;
    
    uploadStatus.textContent = 'Uploading...';
    
    const formData = new FormData();
    formData.append('file', file);
    
    try {
        const res = await fetch('/api/upload/', {
            method: 'POST',
            body: formData
        });
        const data = await res.json();
        
        if (res.ok) {
            uploadStatus.textContent = 'Upload complete!';
            hasDocument = true;
            
            const docElement = document.createElement('div');
            docElement.className = 'doc-item active';
            docElement.innerHTML = `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline><line x1="16" y1="13" x2="8" y2="13"></line><line x1="16" y1="17" x2="8" y2="17"></line><polyline points="10 9 9 9 8 9"></polyline></svg> ${file.name}`;
            
            docList.innerHTML = '';
            docList.appendChild(docElement);
            currentDocTitle.textContent = file.name;
            
            addMessage('system', `I have processed "${file.name}". What would you like to know about it?`);
            
            setTimeout(() => {
                uploadStatus.textContent = '';
            }, 3000);
        } else {
            uploadStatus.textContent = `Error: ${data.error}`;
        }
    } catch (err) {
        uploadStatus.textContent = `Error: ${err.message}`;
    }
});

chatForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const query = chatInput.value.trim();
    if (!query) return;
    
    addMessage('user', query);
    chatInput.value = '';
    
    const loadingId = addLoader();
    
    try {
        const res = await fetch('/api/query/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ query })
        });
        
        const data = await res.json();
        removeLoader(loadingId);
        
        if (res.ok) {
            if (data.answer.error) {
                addMessage('system', data.answer.error);
            } else {
                addMessage('system', data.answer.llm_response);
            }
        } else {
            addMessage('system', `Error processing query: ${data.error || 'Unknown error'}`);
        }
    } catch (err) {
        removeLoader(loadingId);
        addMessage('system', `Connection error: ${err.message}`);
    }
});

function addMessage(role, text) {
    const msgDiv = document.createElement('div');
    msgDiv.className = `message ${role}`;
    
    const avatar = document.createElement('div');
    avatar.className = 'avatar';
    avatar.textContent = role === 'user' ? 'ME' : 'AI';
    
    const bubble = document.createElement('div');
    bubble.className = 'bubble';
    bubble.textContent = text;
    
    msgDiv.appendChild(avatar);
    msgDiv.appendChild(bubble);
    chatMessages.appendChild(msgDiv);
    
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function addLoader() {
    const id = 'loader-' + Date.now();
    const msgDiv = document.createElement('div');
    msgDiv.className = 'message system loader-msg';
    msgDiv.id = id;
    
    const avatar = document.createElement('div');
    avatar.className = 'avatar';
    avatar.textContent = 'AI';
    
    const bubble = document.createElement('div');
    bubble.className = 'bubble';
    
    const loader = document.createElement('div');
    loader.className = 'loader';
    loader.innerHTML = '<div class="dot"></div><div class="dot"></div><div class="dot"></div>';
    
    bubble.appendChild(loader);
    msgDiv.appendChild(avatar);
    msgDiv.appendChild(bubble);
    chatMessages.appendChild(msgDiv);
    
    chatMessages.scrollTop = chatMessages.scrollHeight;
    return id;
}

function removeLoader(id) {
    const loader = document.getElementById(id);
    if (loader) {
        loader.remove();
    }
}
