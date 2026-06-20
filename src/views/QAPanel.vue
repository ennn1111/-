<template>
  <div class="qa-panel-page">
    <NavBar />
    <div class="page-container">
      <!-- 页面头部 -->
      <div class="page-header">
        <div class="header-content">
          <h1>智能答疑</h1>
          <p>基于知识库和AI的智能学习助手</p>
        </div>
      </div>

      <div class="qa-container">
        <!-- 侧边栏 - 会话列表 -->
        <div class="sidebar">
          <div class="sidebar-header">
            <button class="new-chat-btn" @click="startNewChat">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M12 4v16m8-8H4"/>
              </svg>
              新对话
            </button>
          </div>
          
          <div class="session-list">
            <div 
              v-for="session in sessions" 
              :key="session.session_id"
              class="session-item"
              :class="{ active: currentSessionId === session.session_id }"
              @click="loadSession(session.session_id)"
            >
              <div class="session-icon">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>
                </svg>
              </div>
              <div class="session-info">
                <span class="session-title">{{ session.first_question }}</span>
                <span class="session-time">{{ formatTime(session.created_at) }}</span>
              </div>
              <button class="delete-session" @click.stop="deleteSession(session.session_id)">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M19 7l-.867 12.142A2 2 0 0 1 16.138 21H7.862a2 2 0 0 1-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 0 0-1-1h-4a1 1 0 0 0-1 1v3M4 7h16"/>
                </svg>
              </button>
            </div>
          </div>
        </div>

        <!-- 主聊天区域 -->
        <div class="chat-area">
          <!-- 空状态 -->
          <div class="empty-chat" v-if="!currentSessionId">
            <div class="empty-icon">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>
              </svg>
            </div>
            <h3>开始智能答疑</h3>
            <p>提出您的问题，AI助手将为您解答</p>
            <button class="start-btn" @click="startNewChat">开始新对话</button>
          </div>

          <!-- 聊天消息 -->
          <div class="chat-messages" v-else ref="chatContainer">
            <div 
              v-for="(message, index) in currentMessages" 
              :key="message.id"
              class="message-wrapper"
              :class="{ 'is-user': message.is_user }"
            >
              <div class="message-avatar">
                <svg v-if="message.is_user" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/>
                  <circle cx="12" cy="7" r="4"/>
                </svg>
                <svg v-else viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 1 1 7.072 0l-.548.547A3.374 3.374 0 0 0 14 18.469V19a2 2 0 1 1-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z"/>
                </svg>
              </div>
              <div class="message-content">
                <div class="message-header">
                  <span class="sender-name">{{ message.is_user ? '我' : '智能助手' }}</span>
                  <span class="message-time">{{ formatTime(message.created_at) }}</span>
                </div>
                <div class="message-text">{{ message.question }}</div>
                <div v-if="message.answer" class="answer-content">
                  <div class="answer-text">{{ message.answer }}</div>
                  <div v-if="message.knowledge_sources && message.knowledge_sources.length > 0" class="knowledge-sources">
                    <span class="sources-label">参考资料:</span>
                    <div class="sources-list">
                      <div 
                        v-for="source in message.knowledge_sources" 
                        :key="source.id"
                        class="source-item"
                      >
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                          <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
                        </svg>
                        <span>{{ source.title }}</span>
                      </div>
                    </div>
                  </div>
                </div>
                <div v-if="message.is_user && !message.answer" class="loading-indicator">
                  <div class="loading-dots">
                    <span></span>
                    <span></span>
                    <span></span>
                  </div>
                </div>
                <div v-if="!message.is_user && message.helpfulness_score === null" class="feedback-buttons">
                  <button class="feedback-btn helpful" @click="submitFeedback(message.id, 5)">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                      <path d="M20 8l-8 12L4 12"/>
                    </svg>
                    有帮助
                  </button>
                  <button class="feedback-btn not-helpful" @click="submitFeedback(message.id, 1)">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                      <path d="M12 20V10"/>
                      <path d="M18 20V4"/>
                      <path d="M6 20V16"/>
                    </svg>
                    没帮助
                  </button>
                </div>
                <div v-if="message.helpfulness_score" class="feedback-result">
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="M5 13l4 4L19 7"/>
                  </svg>
                  感谢您的反馈
                </div>
              </div>
            </div>
          </div>

          <!-- 输入区域 -->
          <div class="input-area" v-if="currentSessionId">
            <div class="input-tools">
              <button class="tool-btn" @click="selectImage">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <rect x="3" y="3" width="18" height="18" rx="2" ry="2"/>
                  <circle cx="8.5" cy="8.5" r="1.5"/>
                  <polyline points="21 15 16 10 5 21"/>
                </svg>
              </button>
              <button class="tool-btn" @click="selectFile">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
                  <polyline points="7 10 12 15 17 10"/>
                  <line x1="12" y1="15" x2="12" y2="3"/>
                </svg>
              </button>
            </div>
            <div class="input-wrapper">
              <textarea 
                v-model="questionInput"
                @keydown.enter.exact.prevent="sendMessage"
                placeholder="输入您的问题..."
                rows="1"
                ref="inputRef"
              ></textarea>
              <button 
                class="send-btn" 
                :disabled="!questionInput.trim()"
                @click="sendMessage"
              >
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/>
                  <polyline points="22 4 12 14.01 9 11.01"/>
                </svg>
              </button>
            </div>
            <div class="quick-questions">
              <span class="label">快速提问：</span>
              <button 
                v-for="question in quickQuestions" 
                :key="question"
                class="quick-btn"
                @click="sendQuickQuestion(question)"
              >
                {{ question }}
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick, onMounted } from 'vue'
import NavBar from '../components/NavBar.vue'
import { request } from '../utils/axios'

const studentId = ref(1)
const currentSessionId = ref(null)
const currentMessages = ref([])
const sessions = ref([])
const questionInput = ref('')
const chatContainer = ref(null)
const inputRef = ref(null)

const quickQuestions = [
  '什么是机器学习？',
  '如何提高学习效率？',
  '推荐学习资源',
  '我的薄弱点是什么？'
]

const formatTime = (timestamp) => {
  if (!timestamp) return ''
  const date = new Date(timestamp)
  const now = new Date()
  const diff = now.getTime() - date.getTime()
  
  if (diff < 60000) return '刚刚'
  if (diff < 3600000) return `${Math.floor(diff / 60000)}分钟前`
  if (diff < 86400000) return `${Math.floor(diff / 3600000)}小时前`
  
  return `${date.getMonth() + 1}/${date.getDate()}`
}

const loadSessions = async () => {
  try {
    const res = await request.get(`/api/qa/sessions/${studentId.value}`)
    if (res.code === 200) {
      sessions.value = res.data.sessions || []
    }
  } catch (error) {
    console.error('加载会话失败:', error)
  }
}

const startNewChat = () => {
  currentSessionId.value = null
  currentMessages.value = []
}

const loadSession = async (sessionId) => {
  currentSessionId.value = sessionId
  try {
    const res = await request.get(`/api/qa/session/${studentId.value}`, { session_id: sessionId })
    if (res.code === 200) {
      currentMessages.value = res.data.messages.map(msg => ({
        ...msg,
        is_user: false
      }))
      
      // 将用户问题标记为用户消息
      currentMessages.value.forEach(msg => {
        if (msg.question_type === 'question') {
          msg.is_user = true
        }
      })
      
      scrollToBottom()
    }
  } catch (error) {
    console.error('加载会话失败:', error)
  }
}

const deleteSession = async (sessionId) => {
  if (!confirm('确定删除此会话？')) return
  
  try {
    const res = await request.delete(`/api/qa/session/${sessionId}`, { student_id: studentId.value })
    if (res.code === 200) {
      await loadSessions()
      if (currentSessionId.value === sessionId) {
        startNewChat()
      }
    }
  } catch (error) {
    console.error('删除会话失败:', error)
  }
}

const sendMessage = async () => {
  const question = questionInput.value.trim()
  if (!question) return
  
  // 添加用户消息
  const userMessage = {
    id: Date.now(),
    session_id: currentSessionId.value,
    question,
    answer: null,
    is_user: true,
    created_at: new Date().toISOString(),
    knowledge_sources: [],
    helpfulness_score: null
  }
  currentMessages.value.push(userMessage)
  questionInput.value = ''
  
  scrollToBottom()
  
  try {
    const res = await request.post(`/api/qa/ask?student_id=${studentId.value}`, {
      question,
      session_id: currentSessionId.value
    })
    
    if (res.code === 200) {
      // 更新会话ID
      if (!currentSessionId.value) {
        currentSessionId.value = res.data.session_id
      }
      
      // 更新消息
      const index = currentMessages.value.findIndex(m => m.id === userMessage.id)
      if (index > -1) {
        currentMessages.value[index] = {
          ...currentMessages.value[index],
          answer: res.data.answer,
          answer_type: res.data.answer_type,
          knowledge_sources: res.data.knowledge_sources || [],
          session_id: res.data.session_id,
          is_user: true
        }
      }
      
      await loadSessions()
      scrollToBottom()
    }
  } catch (error) {
    console.error('发送消息失败:', error)
    const index = currentMessages.value.findIndex(m => m.id === userMessage.id)
    if (index > -1) {
      currentMessages.value[index].answer = '抱歉，暂时无法回答您的问题，请稍后再试。'
    }
  }
}

const sendQuickQuestion = (question) => {
  questionInput.value = question
  sendMessage()
}

const submitFeedback = async (recordId, score) => {
  try {
    const res = await request.post('/api/qa/feedback', {
      record_id: recordId,
      helpfulness_score: score
    })
    
    if (res.code === 200) {
      const message = currentMessages.value.find(m => m.id === recordId)
      if (message) {
        message.helpfulness_score = score
      }
    }
  } catch (error) {
    console.error('提交反馈失败:', error)
  }
}

const selectImage = () => {
  alert('图片上传功能开发中...')
}

const selectFile = () => {
  alert('文件上传功能开发中...')
}

const scrollToBottom = () => {
  nextTick(() => {
    if (chatContainer.value) {
      chatContainer.value.scrollTop = chatContainer.value.scrollHeight
    }
  })
}

onMounted(() => {
  loadSessions()
})
</script>

<style scoped>
.qa-panel-page {
  min-height: 100vh;
  background: linear-gradient(135deg, #f5f7fa 0%, #e4e8f0 100%);
}

.page-container {
  padding-top: 80px;
  height: calc(100vh - 80px);
}

.page-header {
  padding: 0 24px 20px;
}

.header-content h1 {
  font-size: 28px;
  font-weight: 700;
  color: #303133;
  margin-bottom: 8px;
}

.header-content p {
  font-size: 14px;
  color: #909399;
}

.qa-container {
  display: flex;
  height: calc(100% - 80px);
  margin: 0 24px;
  gap: 20px;
}

/* 侧边栏 */
.sidebar {
  width: 280px;
  background: #fff;
  border-radius: 16px;
  display: flex;
  flex-direction: column;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.06);
}

.sidebar-header {
  padding: 16px;
  border-bottom: 1px solid #f2f6fc;
}

.new-chat-btn {
  width: 100%;
  padding: 12px;
  background: linear-gradient(135deg, #4080ff, #67c23a);
  color: #fff;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 500;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  cursor: pointer;
  transition: opacity 0.3s;
}

.new-chat-btn svg {
  width: 16px;
  height: 16px;
}

.new-chat-btn:hover {
  opacity: 0.9;
}

.session-list {
  flex: 1;
  overflow-y: auto;
  padding: 8px;
}

.session-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
  position: relative;
}

.session-item:hover {
  background: #f5f7fa;
}

.session-item.active {
  background: rgba(64, 128, 255, 0.1);
}

.session-icon {
  width: 40px;
  height: 40px;
  background: #f5f7fa;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.session-icon svg {
  width: 18px;
  height: 18px;
  color: #4080ff;
}

.session-info {
  flex: 1;
  overflow: hidden;
}

.session-title {
  display: block;
  font-size: 14px;
  color: #303133;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.session-time {
  font-size: 12px;
  color: #909399;
}

.delete-session {
  width: 28px;
  height: 28px;
  border: none;
  background: transparent;
  border-radius: 6px;
  cursor: pointer;
  opacity: 0;
  transition: all 0.2s;
  display: flex;
  align-items: center;
  justify-content: center;
}

.session-item:hover .delete-session {
  opacity: 1;
}

.delete-session:hover {
  background: #f5f5f5;
}

.delete-session svg {
  width: 14px;
  height: 14px;
  color: #909399;
}

/* 聊天区域 */
.chat-area {
  flex: 1;
  background: #fff;
  border-radius: 16px;
  display: flex;
  flex-direction: column;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.06);
  overflow: hidden;
}

.empty-chat {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 40px;
}

.empty-icon {
  width: 80px;
  height: 80px;
  background: rgba(64, 128, 255, 0.1);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 20px;
}

.empty-icon svg {
  width: 40px;
  height: 40px;
  color: #4080ff;
}

.empty-chat h3 {
  font-size: 18px;
  color: #303133;
  margin-bottom: 8px;
}

.empty-chat p {
  font-size: 14px;
  color: #909399;
  margin-bottom: 24px;
}

.start-btn {
  padding: 12px 28px;
  background: linear-gradient(135deg, #4080ff, #67c23a);
  color: #fff;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
}

/* 聊天消息 */
.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 24px;
}

.message-wrapper {
  display: flex;
  gap: 12px;
  margin-bottom: 20px;
}

.message-wrapper.is-user {
  flex-direction: row-reverse;
}

.message-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.message-wrapper:not(.is-user) .message-avatar {
  background: linear-gradient(135deg, #4080ff, #67c23a);
}

.message-wrapper.is-user .message-avatar {
  background: #f5f7fa;
}

.message-avatar svg {
  width: 20px;
  height: 20px;
  color: #fff;
}

.message-wrapper.is-user .message-avatar svg {
  color: #4080ff;
}

.message-content {
  max-width: 70%;
}

.message-wrapper.is-user .message-content {
  text-align: right;
}

.message-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 6px;
}

.message-wrapper.is-user .message-header {
  justify-content: flex-end;
}

.sender-name {
  font-size: 13px;
  font-weight: 600;
  color: #303133;
}

.message-time {
  font-size: 12px;
  color: #909399;
}

.message-text {
  background: #f5f7fa;
  padding: 12px 16px;
  border-radius: 12px;
  font-size: 14px;
  line-height: 1.5;
  color: #303133;
}

.message-wrapper.is-user .message-text {
  background: linear-gradient(135deg, #4080ff, #67c23a);
  color: #fff;
}

.answer-content {
  margin-top: 8px;
}

.answer-text {
  background: #fff;
  border: 1px solid #e4e7ed;
  padding: 14px 16px;
  border-radius: 12px;
  font-size: 14px;
  line-height: 1.7;
  color: #606266;
}

.knowledge-sources {
  margin-top: 12px;
  padding: 10px 12px;
  background: #fafafa;
  border-radius: 8px;
}

.sources-label {
  font-size: 12px;
  color: #909399;
  margin-bottom: 8px;
  display: block;
}

.sources-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.source-item {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 4px 10px;
  background: #fff;
  border-radius: 4px;
  font-size: 12px;
  color: #4080ff;
}

.source-item svg {
  width: 12px;
  height: 12px;
}

.loading-indicator {
  margin-top: 10px;
}

.loading-dots {
  display: flex;
  gap: 4px;
  justify-content: flex-start;
}

.message-wrapper.is-user .loading-dots {
  justify-content: flex-end;
}

.loading-dots span {
  width: 8px;
  height: 8px;
  background: #c0c4cc;
  border-radius: 50%;
  animation: dotPulse 1.4s infinite ease-in-out;
}

.loading-dots span:nth-child(2) {
  animation-delay: 0.2s;
}

.loading-dots span:nth-child(3) {
  animation-delay: 0.4s;
}

@keyframes dotPulse {
  0%, 80%, 100% {
    transform: scale(0.6);
    opacity: 0.5;
  }
  40% {
    transform: scale(1);
    opacity: 1;
  }
}

.feedback-buttons {
  display: flex;
  gap: 10px;
  margin-top: 10px;
}

.message-wrapper.is-user .feedback-buttons {
  justify-content: flex-end;
}

.feedback-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 14px;
  border: 1px solid #e4e7ed;
  border-radius: 20px;
  font-size: 12px;
  background: #fff;
  cursor: pointer;
  transition: all 0.2s;
}

.feedback-btn svg {
  width: 14px;
  height: 14px;
}

.feedback-btn.helpful {
  color: #67c23a;
  border-color: #67c23a;
}

.feedback-btn.not-helpful {
  color: #f56c6c;
  border-color: #f56c6c;
}

.feedback-btn:hover {
  opacity: 0.8;
}

.feedback-result {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-top: 10px;
  font-size: 12px;
  color: #67c23a;
}

.feedback-result svg {
  width: 14px;
  height: 14px;
}

/* 输入区域 */
.input-area {
  padding: 16px 24px;
  border-top: 1px solid #f2f6fc;
}

.input-tools {
  display: flex;
  gap: 8px;
  margin-bottom: 12px;
}

.tool-btn {
  width: 36px;
  height: 36px;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  background: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.2s;
}

.tool-btn svg {
  width: 16px;
  height: 16px;
  color: #909399;
}

.tool-btn:hover {
  background: #f5f7fa;
  border-color: #4080ff;
}

.input-wrapper {
  display: flex;
  gap: 12px;
  align-items: flex-end;
}

.input-wrapper textarea {
  flex: 1;
  padding: 12px 16px;
  border: 1px solid #e4e7ed;
  border-radius: 12px;
  font-size: 14px;
  resize: none;
  outline: none;
  font-family: inherit;
  max-height: 120px;
  overflow-y: auto;
}

.input-wrapper textarea:focus {
  border-color: #4080ff;
}

.send-btn {
  width: 44px;
  height: 44px;
  background: linear-gradient(135deg, #4080ff, #67c23a);
  border: none;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: opacity 0.3s;
}

.send-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.send-btn svg {
  width: 18px;
  height: 18px;
  color: #fff;
}

.quick-questions {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-top: 12px;
  flex-wrap: wrap;
}

.quick-questions .label {
  font-size: 12px;
  color: #909399;
}

.quick-btn {
  padding: 4px 12px;
  background: #f5f7fa;
  border: none;
  border-radius: 16px;
  font-size: 12px;
  color: #606266;
  cursor: pointer;
  transition: all 0.2s;
}

.quick-btn:hover {
  background: rgba(64, 128, 255, 0.1);
  color: #4080ff;
}

/* 响应式 */
@media (max-width: 768px) {
  .sidebar {
    display: none;
  }
  
  .message-content {
    max-width: 85%;
  }
}
</style>
