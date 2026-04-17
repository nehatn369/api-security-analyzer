<template>
  <div class="chat-view">
    <div class="card">
      <h2>💬 AI Security Assistant</h2>
      <p class="subtitle">Ask questions about API security and get AI-powered guidance</p>

      <div class="chat-container">
        <div class="messages">
          <div 
            v-for="(message, index) in messages" 
            :key="index"
            class="message"
            :class="message.role"
          >
            <div class="message-avatar">
              {{ message.role === 'user' ? '👤' : '🤖' }}
            </div>
            <div class="message-content">
              <p>{{ message.content }}</p>
              <small>{{ formatTime(message.timestamp) }}</small>
            </div>
          </div>
          
          <div v-if="loading" class="message assistant">
            <div class="message-avatar">🤖</div>
            <div class="message-content">
              <div class="loading"></div>
            </div>
          </div>
        </div>

        <div class="input-area">
          <textarea 
            v-model="userMessage"
            placeholder="Ask about API security, vulnerabilities, fixes..."
            @keydown.enter.ctrl="sendMessage"
            rows="3"
          ></textarea>
          <button 
            @click="sendMessage" 
            :disabled="!userMessage || loading"
            class="btn btn-primary"
          >
            Send Message
          </button>
        </div>
      </div>

      <div v-if="context" class="context-info">
        <h3>📌 Current Context</h3>
        <p><strong>Vulnerability:</strong> {{ context.type }}</p>
        <p><strong>Severity:</strong> {{ context.severity }}</p>
      </div>
    </div>
  </div>
</template>

<script>
import { chatGuidance } from '../services/api'

export default {
  name: 'ChatView',
  props: {
    context: Object
  },
  data() {
    return {
      userMessage: '',
      messages: [
        {
          role: 'assistant',
          content: 'Hello! I\'m your AI Security Assistant. I can help you understand vulnerabilities, provide fix suggestions, and answer security-related questions. What would you like to know?',
          timestamp: new Date()
        }
      ],
      loading: false,
      sessionId: null
    }
  },
  mounted() {
    this.sessionId = this.generateSessionId()
  },
  methods: {
    async sendMessage() {
      if (!this.userMessage.trim()) return

      const message = this.userMessage
      this.userMessage = ''

      // Add user message
      this.messages.push({
        role: 'user',
        content: message,
        timestamp: new Date()
      })

      this.loading = true

      try {
        const response = await chatGuidance(message, this.sessionId, this.context)
        
        this.messages.push({
          role: 'assistant',
          content: response.content,
          timestamp: new Date(response.timestamp)
        })
      } catch (err) {
        this.messages.push({
          role: 'assistant',
          content: 'Sorry, I encountered an error processing your message. Please try again.',
          timestamp: new Date()
        })
      } finally {
        this.loading = false
      }
    },

    formatTime(date) {
      if (!date) return ''
      const d = new Date(date)
      return d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    },

    generateSessionId() {
      return Date.now().toString(36) + Math.random().toString(36).substr(2)
    }
  }
}
</script>

<style scoped>
.chat-view {
  max-width: 800px;
}

.subtitle {
  color: #666;
  margin-bottom: 2rem;
}

.chat-container {
  display: flex;
  flex-direction: column;
  height: 600px;
  border: 1px solid #ddd;
  border-radius: 8px;
  overflow: hidden;
  background: white;
}

.messages {
  flex: 1;
  overflow-y: auto;
  padding: 1.5rem;
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.message {
  display: flex;
  gap: 1rem;
  animation: slideIn 0.3s ease;
}

.message.user {
  justify-content: flex-end;
}

@keyframes slideIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.message-avatar {
  font-size: 1.5rem;
  min-width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.message-content {
  background: #f0f0f0;
  padding: 1rem;
  border-radius: 8px;
  max-width: 70%;
}

.message.user .message-content {
  background: #667eea;
  color: white;
}

.message-content p {
  margin: 0 0 0.5rem 0;
  line-height: 1.5;
}

.message-content small {
  font-size: 0.8rem;
  opacity: 0.7;
}

.input-area {
  border-top: 1px solid #ddd;
  padding: 1.5rem;
  display: flex;
  gap: 1rem;
}

textarea {
  flex: 1;
  padding: 0.8rem;
  border: 1px solid #ddd;
  border-radius: 6px;
  font-family: inherit;
  resize: none;
}

textarea:focus {
  outline: none;
  border-color: #667eea;
}

.btn {
  white-space: nowrap;
}

.context-info {
  margin-top: 1.5rem;
  padding: 1rem;
  background: #f0f7ff;
  border-radius: 6px;
  border-left: 4px solid #667eea;
}

.context-info h3 {
  margin-top: 0;
}

.context-info p {
  margin: 0.5rem 0;
}

@media (max-width: 768px) {
  .chat-container {
    height: 400px;
  }
  
  .message-content {
    max-width: 100%;
  }
  
  .input-area {
    flex-direction: column;
  }
  
  .btn {
    width: 100%;
  }
}
</style>
