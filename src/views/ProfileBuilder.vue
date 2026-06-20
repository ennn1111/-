<template>
  <div class="profile-builder-page">
    <NavBar />
    <div class="page-container">
      <div class="main-content">
        <div class="chat-section">
          <div class="section-header">
            <h2>对话构建学习画像</h2>
            <p>通过自然语言对话，智能构建您的学习画像</p>
          </div>
          
          <div class="messages-container" ref="messagesContainer">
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
                  <span v-else>{{ message.content }}</span>
                </div>
                <span class="message-time">{{ message.time }}</span>
              </div>
            </div>
            
            <div v-if="loading" class="loading-indicator">
              <div class="loading-dots">
                <span></span>
                <span></span>
                <span></span>
              </div>
              <span class="loading-text">正在分析您的对话...</span>
            </div>
          </div>
          
          <div class="input-area">
            <textarea 
              v-model="inputMessage"
              placeholder="请输入您的学习情况，例如：我是计算机专业学生，喜欢人工智能，想学习机器学习..."
              class="chat-input"
              @keydown.enter.exact.prevent="sendMessage"
            ></textarea>
            <button 
              class="send-btn"
              :disabled="!inputMessage.trim() || loading"
              @click="sendMessage"
            >
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>
              </svg>
            </button>
          </div>
        </div>
        
        <div class="profile-section">
          <div class="section-header">
            <h2>学习画像</h2>
            <span class="update-badge" v-if="profileUpdated">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <polyline points="20 6 9 17 4 12"/>
              </svg>
              画像已更新
            </span>
          </div>
          
          <div v-if="profileData" class="profile-cards">
            <div class="card basic-info">
              <div class="card-header">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z"/>
                </svg>
                <span>基础信息</span>
              </div>
              <div class="card-content">
                <div class="info-item">
                  <label>专业方向</label>
                  <span :class="{ empty: !profileData.major }">{{ profileData.major || '暂无' }}</span>
                </div>
                <div class="info-item">
                  <label>知识水平</label>
                  <span :class="{ empty: !profileData.knowledge_level }">
                    {{ levelMap[profileData.knowledge_level] || '暂无' }}
                  </span>
                </div>
                <div class="info-item">
                  <label>学习节奏</label>
                  <span :class="{ empty: !profileData.learning_pace }">
                    {{ paceMap[profileData.learning_pace] || '暂无' }}
                  </span>
                </div>
                <div class="info-item">
                  <label>学习风格</label>
                  <span :class="{ empty: !profileData.learning_style }">
                    {{ styleMap[profileData.learning_style] || '暂无' }}
                  </span>
                </div>
              </div>
            </div>
            
            <div class="card goals-card">
              <div class="card-header">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"/>
                </svg>
                <span>学习目标</span>
              </div>
              <div class="card-content">
                <div v-if="profileData.learning_goals && profileData.learning_goals.length > 0" class="tag-list">
                  <span 
                    v-for="(goal, idx) in profileData.learning_goals" 
                    :key="idx"
                    class="tag goal-tag"
                  >
                    {{ goal }}
                  </span>
                </div>
                <div v-else class="empty-state">
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z"/>
                  </svg>
                  <span>暂无学习目标</span>
                </div>
              </div>
            </div>
            
            <div class="card strengths-card">
              <div class="card-header">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M11.049 2.927c.3-.921 1.603-.921 1.902 0l1.519 4.674a1 1 0 00.95.69h4.915c.969 0 1.371 1.24.588 1.81l-3.976 2.888a1 1 0 00-.363 1.118l1.518 4.674c.3.922-.755 1.688-1.538 1.118l-3.976-2.888a1 1 0 00-1.176 0l-3.976 2.888c-.783.57-1.838-.197-1.538-1.118l1.518-4.674a1 1 0 00-.363-1.118l-3.976-2.888c-.784-.57-.38-1.81.588-1.81h4.914a1 1 0 00.951-.69l1.519-4.674z"/>
                </svg>
                <span>擅长领域</span>
              </div>
              <div class="card-content">
                <div v-if="profileData.strengths && profileData.strengths.length > 0" class="tag-list">
                  <span 
                    v-for="(strength, idx) in profileData.strengths" 
                    :key="idx"
                    class="tag strength-tag"
                  >
                    {{ strength }}
                  </span>
                </div>
                <div v-else class="empty-state">
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"/>
                  </svg>
                  <span>暂无擅长领域</span>
                </div>
              </div>
            </div>
            
            <div class="card weaknesses-card">
              <div class="card-header">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"/>
                </svg>
                <span>薄弱环节</span>
              </div>
              <div class="card-content">
                <div v-if="profileData.weaknesses && profileData.weaknesses.length > 0" class="tag-list">
                  <span 
                    v-for="(weakness, idx) in profileData.weaknesses" 
                    :key="idx"
                    class="tag weakness-tag"
                  >
                    {{ weakness }}
                  </span>
                </div>
                <div v-else class="empty-state">
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"/>
                  </svg>
                  <span>暂无薄弱环节</span>
                </div>
              </div>
            </div>
            
            <div class="card interests-card">
              <div class="card-header">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"/>
                </svg>
                <span>兴趣领域</span>
              </div>
              <div class="card-content">
                <div v-if="profileData.interests && profileData.interests.length > 0" class="tag-list">
                  <span 
                    v-for="(interest, idx) in profileData.interests" 
                    :key="idx"
                    class="tag interest-tag"
                  >
                    {{ interest }}
                  </span>
                </div>
                <div v-else class="empty-state">
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"/>
                  </svg>
                  <span>暂无兴趣领域</span>
                </div>
              </div>
            </div>
            
            <div class="card preferences-card">
              <div class="card-header">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/>
                  <polyline points="22,6 12,13 2,6"/>
                </svg>
                <span>学习偏好</span>
              </div>
              <div class="card-content">
                <div v-if="profileData.learning_preferences && profileData.learning_preferences.length > 0" class="tag-list">
                  <span 
                    v-for="(pref, idx) in profileData.learning_preferences" 
                    :key="idx"
                    class="tag preference-tag"
                  >
                    {{ pref }}
                  </span>
                </div>
                <div v-else class="empty-state">
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/>
                  </svg>
                  <span>暂无学习偏好</span>
                </div>
              </div>
            </div>
          </div>
          
          <div v-else class="empty-profile">
            <div class="empty-icon">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z"/>
              </svg>
            </div>
            <h3>开始构建学习画像</h3>
            <p>通过左侧对话框描述您的学习情况，系统将自动构建您的学习画像</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>import { ref, nextTick } from 'vue';
import NavBar from '../components/NavBar.vue';
import FlowText from '../components/FlowText.vue';
import { request } from '../utils/axios';
const messages = ref([
 {
 isUser: false,
 content: '您好！我是您的学习画像助手。请告诉我一些关于您的学习情况，例如您的专业、学习目标、擅长领域等，我会帮您构建个性化的学习画像。',
 time: new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' }),
 isTyping: false
 }
]);
const inputMessage = ref('');
const loading = ref(false);
const profileData = ref(null);
const profileUpdated = ref(false);
const messagesContainer = ref(null);
const levelMap = {
 beginner: '入门',
 intermediate: '中级',
 advanced: '高级'
};
const paceMap = {
 slow: '较慢',
 normal: '正常',
 fast: '较快'
};
const styleMap = {
 visual: '视觉型',
 auditory: '听觉型',
 kinesthetic: '动觉型',
 reading: '阅读型'
};
const sendMessage = async () => {
 if (!inputMessage.value.trim() || loading.value)
 return;
 const userMessage = {
 isUser: true,
 content: inputMessage.value,
 time: new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' }),
 isTyping: false
 };
 messages.value.push(userMessage);
 inputMessage.value = '';
 await nextTick(() => {
 scrollToBottom();
 });
 loading.value = true;
 try {
 const response = await request.post('/api/profile/chat', {
 student_id: 1,
 question: userMessage.content
 });
 if (response.code === 200) {
 const botMessage = {
 isUser: false,
 content: response.data.answer,
 time: new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' }),
 isTyping: false
 };
 messages.value.push(botMessage);
 if (response.data.profile_updated && response.data.extracted_features) {
 fetchProfile();
 }
 }
 }
 catch (error) {
 console.error('Failed to send message:', error);
 const errorMessage = {
 isUser: false,
 content: '抱歉，处理您的请求时出现错误，请稍后重试。',
 time: new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' }),
 isTyping: false
 };
 messages.value.push(errorMessage);
 }
 finally {
 loading.value = false;
 await nextTick(() => {
 scrollToBottom();
 });
 }
};
const fetchProfile = async () => {
 try {
 const response = await request.get('/api/profile/1');
 if (response.code === 200) {
 profileData.value = response.data;
 profileUpdated.value = true;
 setTimeout(() => {
 profileUpdated.value = false;
 }, 3000);
 }
 }
 catch (error) {
 console.error('Failed to fetch profile:', error);
 }
};
const scrollToBottom = () => {
 if (messagesContainer.value) {
 messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight;
 }
};
fetchProfile();
</script>

<style scoped>
.profile-builder-page {
  min-height: 100vh;
  background: #f5f7fa;
}

.page-container {
  padding-top: 80px;
  max-width: 1400px;
  margin: 0 auto;
  padding-left: 24px;
  padding-right: 24px;
}

.main-content {
  display: grid;
  grid-template-columns: 2fr 1.2fr;
  gap: 24px;
  height: calc(100vh - 104px);
}

.chat-section {
  background: #fff;
  border-radius: 16px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.section-header {
  padding: 20px 24px;
  border-bottom: 1px solid #f2f6fc;

  h2 {
    font-size: 18px;
    font-weight: 600;
    color: #303133;
    margin-bottom: 4px;
    display: flex;
    align-items: center;
    gap: 12px;
  }

  p {
    font-size: 13px;
    color: #909399;
  }

  .update-badge {
    display: flex;
    align-items: center;
    gap: 6px;
    padding: 4px 12px;
    background: rgba(103, 194, 58, 0.1);
    color: #67c23a;
    border-radius: 4px;
    font-size: 12px;
    animation: pulse 1s infinite;
  }
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.7; }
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
  max-width: 85%;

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
  padding: 14px 18px;
  background: #f5f7fa;
  border-radius: 16px 16px 16px 4px;
  font-size: 14px;
  line-height: 1.6;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
}

.message-time {
  font-size: 12px;
  color: #c0c4cc;
  padding-left: 8px;
}

.loading-indicator {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  background: #f5f7fa;
  border-radius: 16px;
  align-self: flex-start;
}

.loading-dots {
  display: flex;
  gap: 4px;

  span {
    width: 8px;
    height: 8px;
    background: #4080ff;
    border-radius: 50%;
    animation: bounce 1.4s infinite ease-in-out both;

    &:nth-child(1) { animation-delay: -0.32s; }
    &:nth-child(2) { animation-delay: -0.16s; }
    &:nth-child(3) { animation-delay: 0s; }
  }
}

@keyframes bounce {
  0%, 80%, 100% { transform: scale(0); }
  40% { transform: scale(1); }
}

.loading-text {
  font-size: 14px;
  color: #909399;
}

.input-area {
  padding: 20px;
  border-top: 1px solid #f2f6fc;
  display: flex;
  gap: 12px;
}

.chat-input {
  flex: 1;
  min-height: 48px;
  max-height: 120px;
  padding: 12px 16px;
  border: 1px solid #e4e7ed;
  border-radius: 12px;
  font-size: 14px;
  resize: none;
  outline: none;
  transition: border-color 0.3s ease;

  &:focus {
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

.profile-section {
  display: flex;
  flex-direction: column;
  gap: 20px;
  overflow-y: auto;
}

.profile-section .section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0;
  border: none;

  h2 {
    margin-bottom: 0;
  }
}

.profile-cards {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.card {
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  overflow: hidden;
}

.card-header {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 16px 20px;
  background: #fafafa;
  border-bottom: 1px solid #f2f6fc;

  svg {
    width: 18px;
    height: 18px;
    color: #4080ff;
  }

  span {
    font-size: 14px;
    font-weight: 600;
    color: #303133;
  }
}

.card-content {
  padding: 16px 20px;
}

.info-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 0;
  border-bottom: 1px solid #f2f6fc;

  &:last-child {
    border-bottom: none;
  }

  label {
    font-size: 13px;
    color: #909399;
  }

  span {
    font-size: 13px;
    color: #303133;
    font-weight: 500;

    &.empty {
      color: #c0c4cc;
    }
  }
}

.tag-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.tag {
  padding: 6px 12px;
  border-radius: 6px;
  font-size: 13px;
  font-weight: 500;

  &.goal-tag {
    background: rgba(64, 128, 255, 0.1);
    color: #4080ff;
  }

  &.strength-tag {
    background: rgba(103, 194, 58, 0.1);
    color: #67c23a;
  }

  &.weakness-tag {
    background: rgba(245, 108, 108, 0.1);
    color: #f56c6c;
  }

  &.interest-tag {
    background: rgba(230, 162, 60, 0.1);
    color: #e6a23c;
  }

  &.preference-tag {
    background: rgba(144, 147, 153, 0.1);
    color: #606266;
  }
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  padding: 20px;
  color: #c0c4cc;

  svg {
    width: 32px;
    height: 32px;
  }

  span {
    font-size: 13px;
  }
}

.empty-profile {
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  padding: 60px 24px;
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
}

.empty-icon {
  width: 80px;
  height: 80px;
  background: #f5f7fa;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 20px;

  svg {
    width: 40px;
    height: 40px;
    color: #c0c4cc;
  }
}

.empty-profile h3 {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 8px;
}

.empty-profile p {
  font-size: 14px;
  color: #909399;
  line-height: 1.5;
}
</style>