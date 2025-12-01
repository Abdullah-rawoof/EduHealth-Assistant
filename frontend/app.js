// Configuration
const API_URL = 'http://localhost:5000';
let sessionId = 'session_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
let messageCount = 0;
let healthQueryCount = 0;
let educationQueryCount = 0;
let totalResponseTime = 0;
let responseCount = 0;
let chatHistory = [];
let preferredAgent = 'auto';

// DOM Elements
const chatMessages = document.getElementById('chat-messages');
const userInput = document.getElementById('user-input');
const sendBtn = document.getElementById('send-btn');
const charCount = document.getElementById('char-count');
const messagesCount = document.getElementById('messages-count');
const healthQueries = document.getElementById('health-queries');
const educationQueries = document.getElementById('education-queries');
const responseTime = document.getElementById('response-time');
const apiStatus = document.getElementById('api-status');
const geminiStatus = document.getElementById('gemini-status');
const sessionStatus = document.getElementById('session-status');
const agentsStatus = document.getElementById('agents-status');
const agentSelect = document.getElementById('agent-select');
const welcomeTime = document.getElementById('welcome-time');

// Initialize application
document.addEventListener('DOMContentLoaded', function() {
    // Set welcome message time
    const now = new Date();
    welcomeTime.textContent = formatTime(now);
    
    // Initialize counters
    updateCounters();
    updateSessionStatus();
    
    // Check API health
    checkAPIHealth();
    
    // Set up input event listeners
    userInput.addEventListener('input', updateCharCount);
    updateCharCount();
    
    // Set up agent selection
    agentSelect.value = preferredAgent;
    
    // Load chat history from localStorage
    loadChatHistory();
    
    // Focus on input
    userInput.focus();
});

// Format time for display
function formatTime(date) {
    return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
}

// Format date for display
function formatDate(date) {
    return date.toLocaleDateString([], { 
        weekday: 'short', 
        month: 'short', 
        day: 'numeric' 
    });
}

// Update character count
function updateCharCount() {
    const length = userInput.value.length;
    charCount.textContent = `${length}/2000`;
    
    if (length > 2000) {
        charCount.style.color = 'var(--danger-color)';
    } else if (length > 1500) {
        charCount.style.color = 'var(--warning-color)';
    } else {
        charCount.style.color = 'var(--text-tertiary)';
    }
}

// Handle textarea key events
function handleTextareaKey(event) {
    if (event.key === 'Enter' && !event.shiftKey) {
        event.preventDefault();
        sendMessage();
    }
    
    // Auto-resize textarea
    userInput.style.height = 'auto';
    userInput.style.height = Math.min(userInput.scrollHeight, 150) + 'px';
}

// Clear input
function clearInput() {
    userInput.value = '';
    userInput.style.height = 'auto';
    updateCharCount();
    userInput.focus();
}

// Insert example question
function insertExample() {
    const examples = [
        "How can I improve my sleep quality?",
        "Explain quantum computing in simple terms",
        "Create a study plan for learning Spanish in 3 months",
        "What are the symptoms of dehydration and how to prevent it?",
        "Suggest resources for learning web development",
        "How to calculate BMI and what's a healthy range?",
        "What are effective study techniques for math exams?"
    ];
    
    const randomExample = examples[Math.floor(Math.random() * examples.length)];
    userInput.value = randomExample;
    updateCharCount();
    userInput.focus();
}

// Update preferred agent
function updatePreferredAgent() {
    preferredAgent = agentSelect.value;
    
    // Update agent indicator
    const agentIndicator = document.getElementById('agent-indicator');
    const indicators = {
        'auto': 'Auto-select (Recommended)',
        'health': 'Health Agent Selected',
        'education': 'Education Agent Selected',
        'both': 'Both Agents Selected'
    };
    
    agentIndicator.innerHTML = `
        <i class="fas fa-robot"></i>
        <span>${indicators[preferredAgent]}</span>
    `;
}

// Check API health
async function checkAPIHealth() {
    try {
        const response = await fetch(`${API_URL}/api/health-check`, {
            timeout: 5000
        }).catch(error => {
            throw new Error('Network error');
        });
        
        if (response.ok) {
            const data = await response.json();
            
            // Update status indicators
            apiStatus.textContent = 'Connected';
            apiStatus.className = 'status-value active';
            
            geminiStatus.textContent = data.gemini_configured ? 'Online' : 'Offline';
            geminiStatus.className = data.gemini_configured ? 'status-value active' : 'status-value';
            
            agentsStatus.textContent = `${Object.keys(data.agents_loaded || {}).length} Online`;
            agentsStatus.className = 'status-value active';
            
            return true;
        } else {
            throw new Error('API returned error');
        }
    } catch (error) {
        console.error('API health check failed:', error);
        
        // Update status indicators to error state
        apiStatus.textContent = 'Disconnected';
        apiStatus.className = 'status-value';
        apiStatus.style.backgroundColor = 'var(--danger-color)';
        apiStatus.style.color = 'white';
        
        geminiStatus.textContent = 'Offline';
        geminiStatus.className = 'status-value';
        
        return false;
    }
}

// Update session status
function updateSessionStatus() {
    sessionStatus.textContent = 'Active';
    sessionStatus.className = 'status-value active';
    
    // Update session ID in localStorage
    localStorage.setItem('sessionId', sessionId);
    localStorage.setItem('sessionStart', new Date().toISOString());
}

// Update counters
function updateCounters() {
    messagesCount.textContent = messageCount;
    healthQueries.textContent = healthQueryCount;
    educationQueries.textContent = educationQueryCount;
    
    const avgResponseTime = responseCount > 0 ? (totalResponseTime / responseCount / 1000).toFixed(1) : '0';
    responseTime.textContent = `${avgResponseTime}s`;
}

// Send message to AI
async function sendMessage() {
    const message = userInput.value.trim();
    
    if (!message) {
        showNotification('Please enter a message', 'warning');
        return;
    }
    
    if (message.length > 2000) {
        showNotification('Message is too long (max 2000 characters)', 'warning');
        return;
    }
    
    // Add user message to chat
    addMessageToChat(message, 'user', 'You');
    
    // Clear input
    clearInput();
    
    // Show typing indicator
    showTypingIndicator();
    
    const startTime = Date.now();
    
    try {
        // Prepare request data
        const requestData = {
            message: message,
            session_id: sessionId
        };
        
        // Add agent preference if not auto
        if (preferredAgent !== 'auto') {
            requestData.preferred_agent = preferredAgent;
        }
        
        // Send to backend API
        const response = await fetch(`${API_URL}/api/chat`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(requestData),
            signal: AbortSignal.timeout(30000) // 30 second timeout
        });
        
        const endTime = Date.now();
        const responseTimeMs = endTime - startTime;
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        
        // Remove typing indicator
        removeTypingIndicator();
        
        // Update response time stats
        totalResponseTime += responseTimeMs;
        responseCount++;
        
        // Update query counts based on agent type
        if (data.agent_type === 'HealthAgent' || data.agent_type === 'MultiAgent') {
            healthQueryCount++;
        }
        if (data.agent_type === 'EducationAgent' || data.agent_type === 'MultiAgent') {
            educationQueryCount++;
        }
        
        // Add AI response to chat
        const agentInfo = getAgentInfo(data.agent_type);
        addMessageToChat(data.response, 'bot', 'EduHealth Assistant', agentInfo);
        
        // Update agent indicator
        updateAgentIndicator(data.agent_type);
        
        // Update agent tag highlights
        highlightActiveAgent(data.agent_type);
        
        // Update counters
        updateCounters();
        
        // Save to chat history
        saveToChatHistory({
            type: 'user',
            content: message,
            timestamp: new Date().toISOString()
        });
        
        saveToChatHistory({
            type: 'bot',
            content: data.response,
            agent_type: data.agent_type,
            timestamp: new Date().toISOString()
        });
        
    } catch (error) {
        console.error('Error sending message:', error);
        removeTypingIndicator();
        
        // Show error message
        addMessageToChat(
            `Sorry, I encountered an error while processing your request. Please try again. Error: ${error.message}`,
            'bot',
            'EduHealth Assistant',
            getAgentInfo('CoordinatorAgent')
        );
        
        showNotification('Connection error. Please check your network and try again.', 'error');
    }
}

// Get agent info
function getAgentInfo(agentType) {
    const agents = {
        'HealthAgent': {
            name: 'Health Agent',
            icon: 'fas fa-heartbeat',
            color: 'health'
        },
        'EducationAgent': {
            name: 'Education Agent',
            icon: 'fas fa-graduation-cap',
            color: 'education'
        },
        'CoordinatorAgent': {
            name: 'Coordinator Agent',
            icon: 'fas fa-network-wired',
            color: 'coordinator'
        },
        'MultiAgent': {
            name: 'Multi-Agent System',
            icon: 'fas fa-users',
            color: 'multi-agent'
        }
    };
    
    return agents[agentType] || agents['CoordinatorAgent'];
}

// Add message to chat
function addMessageToChat(content, sender, senderName, agentInfo = null) {
    messageCount++;
    
    // Create message element
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${sender}`;
    
    const timestamp = new Date();
    
    // Determine icon based on sender
    const icon = sender === 'bot' ? 'fas fa-robot' : 'fas fa-user';
    
    // Build message HTML
    let messageHTML = `
        <div class="message-header">
            <div class="message-sender">
                <i class="${icon}"></i>
                <span>${senderName}</span>
            </div>
            <div class="message-time">${formatTime(timestamp)}</div>
        </div>
        <div class="message-content">${formatMessageContent(content)}</div>
    `;
    
    // Add agent footer for bot messages
    if (sender === 'bot' && agentInfo) {
        messageHTML += `
            <div class="message-footer">
                <span class="agent-tag-small ${agentInfo.color}">
                    <i class="${agentInfo.icon}"></i>
                    ${agentInfo.name}
                </span>
            </div>
        `;
    }
    
    messageDiv.innerHTML = messageHTML;
    
    // Insert before typing indicator if it exists, otherwise at end
    const typingIndicator = document.querySelector('.typing-indicator');
    if (typingIndicator && typingIndicator.closest('.message.typing')) {
        chatMessages.insertBefore(messageDiv, typingIndicator.closest('.message.typing'));
    } else {
        chatMessages.appendChild(messageDiv);
    }
    
    // Scroll to bottom
    scrollToBottom();
}

// Format message content (basic markdown support)
function formatMessageContent(content) {
    let formatted = content;
    
    // Convert markdown-style bold
    formatted = formatted.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    
    // Convert markdown-style italic
    formatted = formatted.replace(/\*(.*?)\*/g, '<em>$1</em>');
    
    // Convert URLs to links
    formatted = formatted.replace(
        /(https?:\/\/[^\s]+)/g,
        '<a href="$1" target="_blank" rel="noopener noreferrer">$1</a>'
    );
    
    // Convert bullet points
    formatted = formatted.replace(/^•\s+(.*?)$/gm, '<li>$1</li>');
    formatted = formatted.replace(/(<li>.*<\/li>)/s, '<ul>$1</ul>');
    
    // Convert numbered lists
    let inList = false;
    const lines = formatted.split('\n');
    let result = [];
    
    for (const line of lines) {
        const listMatch = line.match(/^(\d+)\.\s+(.*)$/);
        
        if (listMatch) {
            if (!inList) {
                result.push('<ol>');
                inList = true;
            }
            result.push(`<li>${listMatch[2]}</li>`);
        } else {
            if (inList) {
                result.push('</ol>');
                inList = false;
            }
            result.push(line);
        }
    }
    
    if (inList) {
        result.push('</ol>');
    }
    
    formatted = result.join('\n');
    
    // Convert headers (## Header)
    formatted = formatted.replace(/^##\s+(.*?)$/gm, '<h3>$1</h3>');
    
    // Convert subheaders (### Subheader)
    formatted = formatted.replace(/^###\s+(.*?)$/gm, '<h4>$1</h4>');
    
    // Preserve line breaks
    formatted = formatted.replace(/\n/g, '<br>');
    
    return formatted;
}

// Show typing indicator
function showTypingIndicator() {
    const typingTemplate = document.getElementById('typing-template');
    const typingClone = typingTemplate.content.cloneNode(true);
    chatMessages.appendChild(typingClone);
    scrollToBottom();
}

// Remove typing indicator
function removeTypingIndicator() {
    const typingIndicator = document.querySelector('.message.typing');
    if (typingIndicator) {
        typingIndicator.remove();
    }
}

// Update agent indicator
function updateAgentIndicator(agentType) {
    const agentIndicator = document.getElementById('agent-indicator');
    const agentInfo = getAgentInfo(agentType);
    
    agentIndicator.innerHTML = `
        <i class="${agentInfo.icon}"></i>
        <span>Using ${agentInfo.name}</span>
    `;
    
    agentIndicator.className = `agent-indicator ${agentInfo.color}`;
}

// Highlight active agent in sidebar
function highlightActiveAgent(agentType) {
    // Reset all tags
    document.querySelectorAll('.agent-tag').forEach(tag => {
        tag.style.boxShadow = 'none';
        tag.style.transform = 'none';
    });
    
    // Highlight active agent
    let agentTagId;
    switch (agentType) {
        case 'HealthAgent':
            agentTagId = 'health-agent-tag';
            break;
        case 'EducationAgent':
            agentTagId = 'education-agent-tag';
            break;
        case 'CoordinatorAgent':
        case 'MultiAgent':
            agentTagId = 'coordinator-agent-tag';
            break;
    }
    
    const activeTag = document.getElementById(agentTagId);
    if (activeTag) {
        activeTag.style.boxShadow = '0 4px 12px rgba(0, 0, 0, 0.15)';
        activeTag.style.transform = 'translateY(-2px)';
        
        // Remove highlight after 3 seconds
        setTimeout(() => {
            activeTag.style.boxShadow = 'none';
            activeTag.style.transform = 'none';
        }, 3000);
    }
}

// Scroll to bottom of chat
function scrollToBottom() {
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// Clear chat
function clearChat() {
    if (confirm('Are you sure you want to clear the chat history?')) {
        // Keep only the welcome message
        const messages = chatMessages.querySelectorAll('.message:not(.welcome)');
        messages.forEach(msg => msg.remove());
        
        // Reset counters (except session)
        messageCount = 0;
        healthQueryCount = 0;
        educationQueryCount = 0;
        totalResponseTime = 0;
        responseCount = 0;
        chatHistory = [];
        
        updateCounters();
        
        // Clear localStorage chat history
        localStorage.removeItem('chatHistory');
        
        showNotification('Chat cleared successfully', 'success');
    }
}

// Export chat
function exportChat() {
    const chatData = {
        sessionId: sessionId,
        exportDate: new Date().toISOString(),
        messages: chatHistory
    };
    
    const blob = new Blob([JSON.stringify(chatData, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `eduhealth-chat-${sessionId}.json`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
    
    showNotification('Chat exported successfully', 'success');
}

// Toggle theme
function toggleTheme() {
    document.body.classList.toggle('dark-mode');
    const themeBtn = document.querySelector('[title="Toggle Theme"] i');
    
    if (document.body.classList.contains('dark-mode')) {
        themeBtn.className = 'fas fa-sun';
        themeBtn.parentNode.title = 'Switch to Light Mode';
        localStorage.setItem('theme', 'dark');
    } else {
        themeBtn.className = 'fas fa-moon';
        themeBtn.parentNode.title = 'Switch to Dark Mode';
        localStorage.setItem('theme', 'light');
    }
}

// Load theme preference
function loadTheme() {
    const savedTheme = localStorage.getItem('theme');
    if (savedTheme === 'dark') {
        document.body.classList.add('dark-mode');
        const themeBtn = document.querySelector('[title="Toggle Theme"] i');
        themeBtn.className = 'fas fa-sun';
        themeBtn.parentNode.title = 'Switch to Light Mode';
    }
}

// Save to chat history
function saveToChatHistory(message) {
    chatHistory.push(message);
    
    // Keep only last 100 messages
    if (chatHistory.length > 100) {
        chatHistory = chatHistory.slice(-100);
    }
    
    // Save to localStorage
    localStorage.setItem('chatHistory', JSON.stringify(chatHistory));
}

// Load chat history
function loadChatHistory() {
    const savedHistory = localStorage.getItem('chatHistory');
    if (savedHistory) {
        try {
            chatHistory = JSON.parse(savedHistory);
            
            // Restore counts
            chatHistory.forEach(msg => {
                if (msg.type === 'user') {
                    messageCount++;
                } else if (msg.type === 'bot') {
                    messageCount++;
                    if (msg.agent_type === 'HealthAgent' || msg.agent_type === 'MultiAgent') {
                        healthQueryCount++;
                    }
                    if (msg.agent_type === 'EducationAgent' || msg.agent_type === 'MultiAgent') {
                        educationQueryCount++;
                    }
                }
            });
            
            updateCounters();
        } catch (error) {
            console.error('Error loading chat history:', error);
            chatHistory = [];
        }
    }
}

// Quick action buttons
function askQuestion(question) {
    userInput.value = question;
    updateCharCount();
    userInput.focus();
}

// Show notification
function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    notification.textContent = message;
    
    // Style the notification
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 15px 20px;
        border-radius: 8px;
        color: white;
        font-weight: 500;
        z-index: 1000;
        animation: slideIn 0.3s ease-out;
        max-width: 300px;
    `;
    
    // Set color based on type
    const colors = {
        'success': '#10b981',
        'error': '#ef4444',
        'warning': '#f59e0b',
        'info': '#3b82f6'
    };
    
    notification.style.backgroundColor = colors[type] || colors.info;
    
    // Add to document
    document.body.appendChild(notification);
    
    // Remove after 3 seconds
    setTimeout(() => {
        notification.style.animation = 'slideOut 0.3s ease-out';
        setTimeout(() => {
            if (notification.parentNode) {
                notification.parentNode.removeChild(notification);
            }
        }, 300);
    }, 3000);
}

// Add CSS animations for notifications
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    
    @keyframes slideOut {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(100%);
            opacity: 0;
        }
    }
`;
document.head.appendChild(style);

// Initialize theme
loadTheme();