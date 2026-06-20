<template>
  <div class="chat-page">
    <NavBar />
    <div class="chat-container">
      <div class="chat-sidebar">
        <div class="sidebar-header">
          <h2>智能对话</h2>
          <button class="new-chat-btn" @click="newChat">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M12 4v16m8-8H4"/>
            </svg>
            新对话
          </button>
        </div>
        <div class="chat-list">
          <div 
            v-for="chat in chatList" 
            :key="chat.id"
            class="chat-item"
            :class="{ active: currentChat === chat.id }"
            @click="selectChat(chat.id)"
          >
            <div class="chat-avatar">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>
              </svg>
            </div>
            <div class="chat-info">
              <span class="chat-title">{{ chat.title }}</span>
              <span class="chat-preview">{{ chat.preview }}</span>
            </div>
            <span class="chat-time">{{ chat.time }}</span>
          </div>
        </div>
      </div>

      <div class="chat-main">
        <div v-if="!currentChat" class="empty-chat">
          <div class="empty-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>
            </svg>
          </div>
          <h3>开始新对话</h3>
          <p>与智能助手进行学习交流，获取个性化的学习建议</p>
        </div>

        <div v-else class="chat-content">
          <div class="chat-header">
            <div class="agent-info">
              <div class="agent-avatar">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/>
                </svg>
              </div>
              <div class="agent-detail">
                <h3>智学助手</h3>
                <span class="online-status">在线</span>
              </div>
            </div>
            <div class="chat-actions">
              <button class="action-btn">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
                  <polyline points="14 2 14 8 20 8"/>
                  <line x1="16" y1="13" x2="8" y2="13"/>
                  <line x1="16" y1="17" x2="8" y2="17"/>
                  <polyline points="10 9 9 9 8 9"/>
                </svg>
              </button>
              <button class="action-btn">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M3 6l3 18L12 12l-9-6z"/>
                  <path d="M21 6l-3 18L12 12l9-6z"/>
                </svg>
              </button>
            </div>
          </div>

          <div class="messages-container" ref="messagesRef">
            <div 
              v-for="(message, index) in messages" 
              :key="index"
              class="message-item"
              :class="{ 'is-user': message.isUser }"
            >
              <div class="message-avatar">
                <svg v-if="message.isUser" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/>
                  <circle cx="12" cy="7" r="4"/>
                </svg>
                <svg v-else viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/>
                </svg>
              </div>
              <div class="message-content">
                <div class="message-bubble">
                  <FlowText v-if="message.isTyping" :text="message.content" />
                  <MarkdownViewer v-else :content="message.content" />
                </div>
                <span class="message-time">{{ message.time }}</span>
              </div>
            </div>
          </div>

          <div class="chat-input-area">
            <div class="input-tools">
              <button class="tool-btn">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
                  <polyline points="14 2 14 8 20 8"/>
                  <line x1="16" y1="13" x2="8" y2="13"/>
                  <line x1="16" y1="17" x2="8" y2="17"/>
                  <polyline points="10 9 9 9 8 9"/>
                </svg>
              </button>
              <button class="tool-btn">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
                  <polyline points="7 10 12 15 17 10"/>
                  <line x1="12" y1="15" x2="12" y2="3"/>
                </svg>
              </button>
            </div>
            <div class="input-wrapper">
              <textarea 
                v-model="inputMessage"
                placeholder="输入您的问题..."
                class="chat-input"
                @keydown.enter.exact="sendMessage"
              ></textarea>
              <button 
                class="send-btn"
                :disabled="!inputMessage.trim()"
                @click="sendMessage"
              >
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>
                </svg>
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick } from 'vue'
import NavBar from '../components/NavBar.vue'
import FlowText from '../components/FlowText.vue'
import MarkdownViewer from '../components/MarkdownViewer.vue'

const currentChat = ref(1)
const inputMessage = ref('')
const messagesRef = ref(null)

const chatList = [
  { id: 1, title: '机器学习入门咨询', preview: '什么是监督学习？', time: '10分钟前' },
  { id: 2, title: 'Python编程问题', preview: '如何使用pandas处理数据？', time: '1小时前' },
  { id: 3, title: '论文写作指导', preview: '论文结构应该怎么安排？', time: '昨天' }
]

const messages = ref([
  { id: 1, isUser: false, content: '您好！我是智学助手，很高兴为您提供学习帮助。请问有什么我可以帮助您的吗？', time: '10:00', isTyping: false },
  { id: 2, isUser: true, content: '你好！我想了解一下什么是机器学习？', time: '10:01', isTyping: false },
  { id: 3, isUser: false, content: '机器学习是人工智能的一个分支，它使计算机系统能够从数据中学习并改进其性能，而无需进行明确编程。\n\n简单来说，机器学习算法使用统计技术使计算机能够从数据中学习。当暴露在新数据中时，这些算法会随着时间的推移提高其准确性。\n\n**主要类型：**\n\n- **监督学习**：使用标记数据进行训练\n- **无监督学习**：从未标记数据中发现模式\n- **强化学习**：通过试错学习\n\n**应用领域：**\n\n- 图像识别\n- 自然语言处理\n- 推荐系统\n- 预测分析', time: '10:02', isTyping: false }
])

const selectChat = (chatId) => {
  currentChat.value = chatId
}

const newChat = () => {
  currentChat.value = null
  messages.value = []
}

const sendMessage = async () => {
  if (!inputMessage.value.trim()) return

  const userMessage = {
    id: messages.value.length + 1,
    isUser: true,
    content: inputMessage.value,
    time: new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' }),
    isTyping: false
  }

  messages.value.push(userMessage)
  inputMessage.value = ''

  await nextTick(() => {
    scrollToBottom()
  })

  const botMessage = {
    id: messages.value.length + 1,
    isUser: false,
    content: '',
    time: new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' }),
    isTyping: true
  }

  messages.value.push(botMessage)

  await nextTick(() => {
    scrollToBottom()
  })

  await new Promise(resolve => setTimeout(resolve, 1500))

  const responseContent = '这是一个很好的问题！机器学习是一个非常广泛的领域，我可以为您详细介绍。\n\n**核心概念：**\n\n1. **训练数据** - 用于训练模型的数据集\n2. **特征** - 数据的属性或特性\n3. **模型** - 从数据中学到的模式\n4. **预测** - 使用模型对新数据进行推断\n\n如果您有具体的学习目标或问题，请随时告诉我！'
  
  const lastMessage = messages.value[messages.value.length - 1]
  lastMessage.content = responseContent
  lastMessage.isTyping = false
}

const scrollToBottom = () => {
  if (messagesRef.value) {
    messagesRef.value.scrollTop = messagesRef.value.scrollHeight
  }
}
</script>

<style scoped>
.chat-page {
  min-height: 100vh;
  background: #f5f7fa;
}

.chat-container {
  display: flex;
  padding-top: 60px;
  height: calc(100vh - 60px);
}

.chat-sidebar {
  width: 320px;
  background: #fff;
  border-right: 1px solid #e4e7ed;
  display: flex;
  flex-direction: column;
}

.sidebar-header {
  padding: 20px;
  border-bottom: 1px solid #e4e7ed;
  display: flex;
  justify-content: space-between;
  align-items: center;

  h2 {
    font-size: 16px;
    font-weight: 600;
    color: #303133;
  }
}

.new-chat-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 16px;
  background: #4080ff;
  color: #fff;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  cursor: pointer;
  transition: opacity 0.3s ease;

  svg {
    width: 16px;
    height: 16px;
  }

  &:hover {
    opacity: 0.9;
  }
}

.chat-list {
  flex: 1;
  overflow-y: auto;
}

.chat-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px;
  cursor: pointer;
  transition: background 0.3s ease;
  border-bottom: 1px solid #f2f6fc;

  &:hover {
    background: #f5f7fa;
  }

  &.active {
    background: rgba(64, 128, 255, 0.05);

    .chat-title {
      color: #4080ff;
    }
  }
}

.chat-avatar {
  width: 40px;
  height: 40px;
  background: linear-gradient(135deg, #4080ff, #67c23a);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;

  svg {
    width: 20px;
    height: 20px;
    color: #fff;
  }
}

.chat-info {
  flex: 1;
  min-width: 0;
}

.chat-title {
  display: block;
  font-size: 14px;
  font-weight: 500;
  color: #303133;
  margin-bottom: 4px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.chat-preview {
  font-size: 12px;
  color: #909399;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.chat-time {
  font-size: 12px;
  color: #c0c4cc;
  flex-shrink: 0;
}

.chat-main {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.empty-chat {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #909399;

  h3 {
    font-size: 18px;
    font-weight: 500;
    color: #606266;
    margin-top: 24px;
    margin-bottom: 8px;
  }

  p {
    font-size: 14px;
  }
}

.empty-icon {
  width: 80px;
  height: 80px;
  background: #f5f7fa;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;

  svg {
    width: 40px;
    height: 40px;
    color: #c0c4cc;
  }
}

.chat-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  background: #f5f7fa;
}

.chat-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 24px;
  background: #fff;
  border-bottom: 1px solid #e4e7ed;
}

.agent-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.agent-avatar {
  width: 44px;
  height: 44px;
  background: linear-gradient(135deg, #4080ff, #67c23a);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;

  svg {
    width: 22px;
    height: 22px;
    color: #fff;
  }
}

.agent-detail {
  h3 {
    font-size: 16px;
    font-weight: 600;
    color: #303133;
    margin-bottom: 2px;
  }
}

.online-status {
  font-size: 12px;
  color: #67c23a;
  display: flex;
  align-items: center;
  gap: 4px;

  &::before {
    content: '';
    width: 8px;
    height: 8px;
    background: #67c23a;
    border-radius: 50%;
  }
}

.chat-actions {
  display: flex;
  gap: 8px;
}

.action-btn {
  width: 36px;
  height: 36px;
  background: #f5f7fa;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;

  svg {
    width: 16px;
    height: 16px;
    color: #606266;
  }

  &:hover {
    background: #e4e7ed;
  }
}

.messages-container {
  flex: 1;
  overflow-y: auto;
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.message-item {
  display: flex;
  gap: 12px;
  max-width: 80%;

  &.is-user {
    margin-left: auto;

    .message-bubble {
      background: #4080ff;
      color: #fff;
      border-radius: 16px 16px 4px 16px;
    }

    .message-avatar {
      background: linear-gradient(135deg, #667eea, #764ba2);
    }
  }
}

.message-avatar {
  width: 40px;
  height: 40px;
  background: linear-gradient(135deg, #4080ff, #67c23a);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;

  svg {
    width: 18px;
    height: 18px;
    color: #fff;
  }
}

.message-content {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.message-bubble {
  background: #fff;
  padding: 14px 18px;
  border-radius: 16px 16px 16px 4px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}

.message-time {
  font-size: 12px;
  color: #c0c4cc;
  padding-left: 8px;
}

.chat-input-area {
  padding: 20px;
  background: #fff;
  border-top: 1px solid #e4e7ed;
}

.input-tools {
  display: flex;
  gap: 8px;
  margin-bottom: 12px;
}

.tool-btn {
  width: 36px;
  height: 36px;
  background: #f5f7fa;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;

  svg {
    width: 16px;
    height: 16px;
    color: #606266;
  }

  &:hover {
    background: #e4e7ed;
  }
}

.input-wrapper {
  display: flex;
  gap: 12px;
  align-items: flex-end;
}

.chat-input {
  flex: 1;
  min-height: 48px;
  max-height: 150px;
  padding: 12px 16px;
  border: 1px solid #e4e7ed;
  border-radius: 12px;
  font-size: 14px;
  resize: none;
  transition: border-color 0.3s ease;

  &:focus {
    outline: none;
    border-color: #4080ff;
  }

  &::placeholder {
    color: #c0c4cc;
  }
}

.send-btn {
  width: 48px;
  height: 48px;
  background: #4080ff;
  border: none;
  border-radius: 12px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: opacity 0.3s ease;

  svg {
    width: 20px;
    height: 20px;
    color: #fff;
  }

  &:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }

  &:hover:not(:disabled) {
    opacity: 0.9;
  }
}
</style>