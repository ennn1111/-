<template>
  <div class="profile-page">
    <NavBar />
    <div class="profile-content">
      <div class="profile-header">
        <div class="avatar-section">
          <div class="avatar">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/>
              <circle cx="12" cy="7" r="4"/>
            </svg>
          </div>
          <div class="user-info">
            <h1>{{ user.username }}</h1>
            <p>{{ user.email }}</p>
            <div class="user-tags">
              <span class="tag">学习者</span>
              <span class="tag">Lv.{{ user.level }}</span>
            </div>
          </div>
        </div>
        <div class="header-stats">
          <div class="stat-item">
            <span class="stat-value">{{ user.stats.courses }}</span>
            <span class="stat-label">完成课程</span>
          </div>
          <div class="stat-item">
            <span class="stat-value">{{ user.stats.hours }}</span>
            <span class="stat-label">学习时长(h)</span>
          </div>
          <div class="stat-item">
            <span class="stat-value">{{ user.stats.achievements }}</span>
            <span class="stat-label">获得成就</span>
          </div>
          <div class="stat-item">
            <span class="stat-value">{{ user.stats.streak }}</span>
            <span class="stat-label">连续天数</span>
          </div>
        </div>
      </div>

      <div class="profile-main">
        <div class="left-section">
          <div class="section-card">
            <div class="section-header">
              <h2>学习成就</h2>
            </div>
            <div class="achievements-grid">
              <div 
                v-for="achievement in achievements" 
                :key="achievement.id"
                class="achievement-item"
                :class="{ locked: !achievement.unlocked }"
              >
                <div class="achievement-icon">
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path :d="achievement.icon"/>
                  </svg>
                </div>
                <div class="achievement-info">
                  <h4>{{ achievement.title }}</h4>
                  <p>{{ achievement.description }}</p>
                </div>
              </div>
            </div>
          </div>

          <div class="section-card">
            <div class="section-header">
              <h2>学习记录</h2>
            </div>
            <div class="learning-history">
              <div 
                v-for="record in learningHistory" 
                :key="record.id"
                class="history-item"
              >
                <div class="history-date">{{ record.date }}</div>
                <div class="history-content">
                  <h4>{{ record.title }}</h4>
                  <p>{{ record.description }}</p>
                  <span class="history-duration">{{ record.duration }}</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        <div class="right-section">
          <div class="section-card">
            <div class="section-header">
              <h2>个人设置</h2>
            </div>
            <div class="settings-list">
              <div class="setting-item">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z"/>
                </svg>
                <span>账号信息</span>
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M9 5l7 7-7 7"/>
                </svg>
              </div>
              <div class="setting-item">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>
                </svg>
                <span>学习目标</span>
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M9 5l7 7-7 7"/>
                </svg>
              </div>
              <div class="setting-item">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"/>
                  <path d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z"/>
                </svg>
                <span>通知设置</span>
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M9 5l7 7-7 7"/>
                </svg>
              </div>
              <div class="setting-item">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z"/>
                </svg>
                <span>隐私设置</span>
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M9 5l7 7-7 7"/>
                </svg>
              </div>
              <div class="setting-item danger">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M3 6l3 18L12 12l-9-6z"/>
                  <path d="M21 6l-3 18L12 12l9-6z"/>
                </svg>
                <span>退出登录</span>
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M9 5l7 7-7 7"/>
                </svg>
              </div>
            </div>
          </div>

          <div class="section-card">
            <div class="section-header">
              <h2>学习目标</h2>
            </div>
            <div class="goal-card">
              <div class="goal-title">本周学习目标</div>
              <div class="goal-progress">
                <div class="progress-circle">
                  <svg viewBox="0 0 100 100">
                    <circle cx="50" cy="50" r="45" fill="none" stroke="#f0f2f5" stroke-width="8"/>
                    <circle 
                      cx="50" cy="50" r="45" 
                      fill="none" 
                      stroke="url(#progressGradient)" 
                      stroke-width="8"
                      stroke-linecap="round"
                      :stroke-dasharray="`${goalProgress * 2.83} 283`"
                      transform="rotate(-90 50 50)"
                    />
                    <defs>
                      <linearGradient id="progressGradient" x1="0%" y1="0%" x2="100%" y2="0%">
                        <stop offset="0%" stop-color="#4080ff"/>
                        <stop offset="100%" stop-color="#67c23a"/>
                      </linearGradient>
                    </defs>
                  </svg>
                  <div class="progress-text">{{ goalProgress }}%</div>
                </div>
                <div class="goal-info">
                  <div class="goal-item">
                    <span class="goal-label">学习时长</span>
                    <span class="goal-value">12/15小时</span>
                  </div>
                  <div class="goal-item">
                    <span class="goal-label">完成课程</span>
                    <span class="goal-value">3/5门</span>
                  </div>
                  <div class="goal-item">
                    <span class="goal-label">获得徽章</span>
                    <span class="goal-value">1/2个</span>
                  </div>
                </div>
              </div>
              <button class="update-goal-btn">更新目标</button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'
import NavBar from '../components/NavBar.vue'

const router = useRouter()
const userStore = useUserStore()

const user = ref({
  username: '学习者',
  email: 'user@example.com',
  level: 8,
  stats: {
    courses: 15,
    hours: 128,
    achievements: 8,
    streak: 12
  }
})

const goalProgress = ref(80)

const achievements = ref([
  { id: 1, title: '初学者', description: '完成第一门课程', icon: 'M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z', unlocked: true },
  { id: 2, title: '坚持不懈', description: '连续学习7天', icon: 'M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z', unlocked: true },
  { id: 3, title: '知识达人', description: '完成10门课程', icon: 'M5 3v4M3 5h4M6 17v4m-2-2h4m5-16l2.286 6.857L21 12l-5.714 2.143L13 21l-2.286-6.857L5 12l5.714-2.143L13 3z', unlocked: true },
  { id: 4, title: '学霸', description: '学习时长超过100小时', icon: 'M11.049 2.927c.3-.921 1.603-.921 1.902 0l1.519 4.674a1 1 0 00.95.69h4.915c.969 0 1.371 1.24.588 1.81l-3.976 2.888a1 1 0 00-.363 1.118l1.518 4.674c.3.922-.755 1.688-1.538 1.118l-3.976-2.888a1 1 0 00-1.176 0l-3.976 2.888c-.783.57-1.838-.197-1.538-1.118l1.518-4.674a1 1 0 00-.363-1.118l-3.976-2.888c-.784-.57-.38-1.81.588-1.81h4.914a1 1 0 00.951-.69l1.519-4.674z', unlocked: true },
  { id: 5, title: '全能选手', description: '完成所有学习路径', icon: 'M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z', unlocked: false },
  { id: 6, title: 'AI专家', description: '完成所有AI相关课程', icon: 'M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z', unlocked: false }
])

const learningHistory = ref([
  { id: 1, date: '今天', title: '机器学习入门', description: '完成第13章：模型评估', duration: '45分钟' },
  { id: 2, date: '昨天', title: 'Python数据分析', description: '完成第8章：数据可视化', duration: '1小时30分钟' },
  { id: 3, date: '3月11日', title: '深度学习实战', description: '完成第5章：卷积神经网络', duration: '2小时' },
  { id: 4, date: '3月10日', title: '机器学习入门', description: '完成第12章：特征工程', duration: '1小时' }
])

const handleLogout = () => {
  userStore.logout()
  router.push('/')
}
</script>

<style scoped>
.profile-page {
  min-height: 100vh;
  background: #f5f7fa;
}

.profile-content {
  padding-top: 80px;
  max-width: 1200px;
  margin: 0 auto;
  padding-left: 24px;
  padding-right: 24px;
}

.profile-header {
  background: linear-gradient(135deg, #4080ff, #67c23a);
  border-radius: 16px;
  padding: 40px;
  margin-bottom: 24px;
  color: #fff;
}

.avatar-section {
  display: flex;
  align-items: center;
  gap: 24px;
  margin-bottom: 32px;
}

.avatar {
  width: 100px;
  height: 100px;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;

  svg {
    width: 50px;
    height: 50px;
  }
}

.user-info h1 {
  font-size: 28px;
  font-weight: 700;
  margin-bottom: 6px;
}

.user-info p {
  font-size: 14px;
  opacity: 0.9;
  margin-bottom: 12px;
}

.user-tags {
  display: flex;
  gap: 10px;
}

.tag {
  padding: 4px 14px;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 20px;
  font-size: 13px;
}

.header-stats {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 24px;
}

.stat-item {
  text-align: center;
}

.stat-value {
  display: block;
  font-size: 28px;
  font-weight: 700;
  margin-bottom: 4px;
}

.stat-label {
  font-size: 13px;
  opacity: 0.9;
}

.profile-main {
  display: grid;
  grid-template-columns: 2fr 1fr;
  gap: 24px;
}

.section-card {
  background: #fff;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  margin-bottom: 24px;
}

.section-header {
  margin-bottom: 20px;

  h2 {
    font-size: 18px;
    font-weight: 600;
    color: #303133;
  }
}

.achievements-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 16px;
}

.achievement-item {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 16px;
  background: #f5f7fa;
  border-radius: 10px;
  transition: all 0.3s ease;

  &:hover:not(.locked) {
    background: rgba(64, 128, 255, 0.08);
  }

  &.locked {
    opacity: 0.5;

    .achievement-icon {
      filter: grayscale(1);
    }
  }
}

.achievement-icon {
  width: 48px;
  height: 48px;
  background: linear-gradient(135deg, #4080ff, #67c23a);
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;

  svg {
    width: 24px;
    height: 24px;
    color: #fff;
  }
}

.achievement-info h4 {
  font-size: 14px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 4px;
}

.achievement-info p {
  font-size: 12px;
  color: #909399;
}

.learning-history {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.history-item {
  display: flex;
  gap: 16px;
  padding-bottom: 16px;
  border-bottom: 1px solid #f2f6fc;

  &:last-child {
    border-bottom: none;
    padding-bottom: 0;
  }
}

.history-date {
  width: 60px;
  font-size: 12px;
  color: #909399;
  flex-shrink: 0;
}

.history-content {
  flex: 1;
}

.history-content h4 {
  font-size: 14px;
  font-weight: 500;
  color: #303133;
  margin-bottom: 4px;
}

.history-content p {
  font-size: 13px;
  color: #909399;
  margin-bottom: 6px;
}

.history-duration {
  font-size: 12px;
  color: #4080ff;
}

.settings-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.setting-item {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 14px 16px;
  border-radius: 10px;
  cursor: pointer;
  transition: background 0.3s ease;

  svg:first-child {
    width: 20px;
    height: 20px;
    color: #606266;
  }

  span {
    flex: 1;
    font-size: 14px;
    color: #303133;
  }

  svg:last-child {
    width: 14px;
    height: 14px;
    color: #c0c4cc;
  }

  &:hover {
    background: #f5f7fa;
  }

  &.danger {
    span {
      color: #f56c6c;
    }

    svg:first-child {
      color: #f56c6c;
    }
  }
}

.goal-card {
  padding: 24px;
  background: linear-gradient(135deg, #f8fafc, #f1f5f9);
  border-radius: 12px;
}

.goal-title {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 20px;
}

.goal-progress {
  display: flex;
  align-items: center;
  gap: 30px;
  margin-bottom: 24px;
}

.progress-circle {
  position: relative;
  width: 100px;
  height: 100px;

  svg {
    width: 100%;
    height: 100%;
  }
}

.progress-text {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  font-size: 20px;
  font-weight: 700;
  color: #4080ff;
}

.goal-info {
  flex: 1;
}

.goal-item {
  display: flex;
  justify-content: space-between;
  padding: 10px 0;
  border-bottom: 1px solid #e2e8f0;

  &:last-child {
    border-bottom: none;
  }
}

.goal-label {
  font-size: 14px;
  color: #606266;
}

.goal-value {
  font-size: 14px;
  font-weight: 600;
  color: #303133;
}

.update-goal-btn {
  width: 100%;
  padding: 12px;
  background: #4080ff;
  color: #fff;
  border: none;
  border-radius: 10px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: opacity 0.3s ease;

  &:hover {
    opacity: 0.9;
  }
}
</style>