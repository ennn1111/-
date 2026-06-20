<template>
  <div class="home-page">
    <NavBar />
    <div class="home-content">
      <div class="hero-section">
        <div class="hero-content">
          <h1 class="hero-title">
            <span class="text-gradient">智能学习助手</span>
          </h1>
          <p class="hero-desc">基于多智能体技术，为您提供个性化的学习体验</p>
          <div class="hero-stats">
            <div class="stat-item">
              <span class="stat-value">5000+</span>
              <span class="stat-label">活跃学习者</span>
            </div>
            <div class="stat-item">
              <span class="stat-value">100+</span>
              <span class="stat-label">学习资源</span>
            </div>
            <div class="stat-item">
              <span class="stat-value">98%</span>
              <span class="stat-label">满意度</span>
            </div>
          </div>
        </div>
        <div class="hero-visual">
          <div class="visual-card">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/>
            </svg>
          </div>
        </div>
      </div>

      <div class="quick-actions">
        <CardItem 
          v-for="action in quickActions" 
          :key="action.title"
          :title="action.title"
          :description="action.desc"
          :badge="action.badge"
          :badge-type="action.badgeType"
          :show-arrow="true"
          @click="handleAction(action.path)"
        >
          <template #meta>
            <span>{{ action.meta }}</span>
          </template>
        </CardItem>
      </div>

      <div class="main-content">
        <div class="left-panel">
          <div class="section-title">
            <h2>学习推荐</h2>
            <a href="/learning" class="view-all">查看全部</a>
          </div>
          <div class="recommend-list">
            <CardItem 
              v-for="item in recommendList" 
              :key="item.title"
              :title="item.title"
              :description="item.desc"
              :image="item.image"
              :badge="item.badge"
              :badge-type="item.badgeType"
              @click="handleAction('/learning')"
            >
              <template #meta>
                <span>{{ item.author }}</span>
                <span>{{ item.views }} 次学习</span>
              </template>
            </CardItem>
          </div>
        </div>

        <div class="right-panel">
          <div class="section-title">
            <h2>学习进度</h2>
          </div>
          <div class="progress-card">
            <div class="progress-header">
              <span class="progress-label">本周学习</span>
              <span class="progress-percent">{{ weeklyProgress }}%</span>
            </div>
            <div class="progress-bar">
              <div class="progress-fill" :style="{ width: `${weeklyProgress}%` }"></div>
            </div>
            <div class="progress-stats">
              <div class="progress-stat">
                <span class="stat-num">12</span>
                <span class="stat-text">学习时长(h)</span>
              </div>
              <div class="progress-stat">
                <span class="stat-num">8</span>
                <span class="stat-text">完成课程</span>
              </div>
              <div class="progress-stat">
                <span class="stat-num">3</span>
                <span class="stat-text">获得徽章</span>
              </div>
            </div>
          </div>

          <div class="section-title">
            <h2>热门话题</h2>
          </div>
          <div class="topics-list">
            <div 
              v-for="(topic, index) in hotTopics" 
              :key="topic"
              class="topic-item"
              :class="{ 'top-three': index < 3 }"
            >
              <span class="topic-rank">{{ index + 1 }}</span>
              <span class="topic-name">{{ topic }}</span>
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
import NavBar from '../components/NavBar.vue'
import CardItem from '../components/CardItem.vue'

const router = useRouter()

const weeklyProgress = ref(75)

const quickActions = [
  { title: '开始智能对话', desc: '与AI助手进行学习交流', badge: '推荐', badgeType: 'primary', meta: '最新功能', path: '/chat' },
  { title: '继续学习', desc: '从上次中断处继续', badge: '进行中', badgeType: 'success', meta: '机器学习入门', path: '/learning' },
  { title: '浏览资源', desc: '探索丰富的学习资料', badge: '更新', badgeType: 'warning', meta: '12个新资源', path: '/resources' }
]

const recommendList = [
  { 
    title: '深度学习入门指南', 
    desc: '从零开始学习深度学习的核心概念和实践技巧', 
    image: 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=deep%20learning%20concept%20visualization%20neural%20network&image_size=landscape_4_3',
    badge: '热门', 
    badgeType: 'danger',
    author: '张教授',
    views: '2.3k'
  },
  { 
    title: 'Python数据分析实战', 
    desc: '掌握数据分析的核心技能，提升数据处理能力', 
    image: 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=data%20analysis%20charts%20graphs%20python&image_size=landscape_4_3',
    badge: '新课', 
    badgeType: 'success',
    author: '李老师',
    views: '1.8k'
  },
  { 
    title: '自然语言处理基础', 
    desc: '深入理解NLP技术，构建智能对话系统', 
    image: 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=natural%20language%20processing%20AI%20chatbot&image_size=landscape_4_3',
    badge: '进阶', 
    badgeType: 'primary',
    author: '王研究员',
    views: '1.5k'
  }
]

const hotTopics = [
  '大语言模型',
  '强化学习',
  '计算机视觉',
  '知识图谱',
  '推荐系统'
]

const handleAction = (path) => {
  router.push(path)
}
</script>

<style scoped>
.home-page {
  min-height: 100vh;
  background: #f5f7fa;
}

.home-content {
  padding-top: 80px;
  max-width: 1400px;
  margin: 0 auto;
  padding-left: 24px;
  padding-right: 24px;
}

.hero-section {
  background: linear-gradient(135deg, #4080ff, #67c23a);
  border-radius: 20px;
  padding: 48px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 32px;
  color: #fff;
}

.hero-title {
  font-size: 42px;
  font-weight: 700;
  margin-bottom: 16px;
}

.text-gradient {
  background: linear-gradient(135deg, #fff, rgba(255, 255, 255, 0.8));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.hero-desc {
  font-size: 18px;
  opacity: 0.9;
  margin-bottom: 32px;
}

.hero-stats {
  display: flex;
  gap: 48px;
}

.stat-item {
  text-align: center;
}

.stat-value {
  display: block;
  font-size: 32px;
  font-weight: 700;
}

.stat-label {
  font-size: 14px;
  opacity: 0.8;
}

.hero-visual {
  width: 200px;
  height: 200px;
}

.visual-card {
  width: 100%;
  height: 100%;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 24px;
  display: flex;
  align-items: center;
  justify-content: center;

  svg {
    width: 80px;
    height: 80px;
  }
}

.quick-actions {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
  margin-bottom: 32px;
}

.main-content {
  display: grid;
  grid-template-columns: 2fr 1fr;
  gap: 24px;
}

.section-title {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;

  h2 {
    font-size: 20px;
    font-weight: 600;
    color: #303133;
  }

  .view-all {
    font-size: 14px;
    color: #4080ff;
    text-decoration: none;

    &:hover {
      text-decoration: underline;
    }
  }
}

.recommend-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.progress-card {
  background: #fff;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  margin-bottom: 24px;
}

.progress-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.progress-label {
  font-size: 14px;
  color: #606266;
}

.progress-percent {
  font-size: 24px;
  font-weight: 700;
  color: #4080ff;
}

.progress-bar {
  height: 8px;
  background: #f0f2f5;
  border-radius: 4px;
  overflow: hidden;
  margin-bottom: 20px;
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, #4080ff, #67c23a);
  border-radius: 4px;
  transition: width 0.5s ease;
}

.progress-stats {
  display: flex;
  justify-content: space-around;
}

.progress-stat {
  text-align: center;
}

.stat-num {
  display: block;
  font-size: 24px;
  font-weight: 600;
  color: #303133;
}

.stat-text {
  font-size: 12px;
  color: #909399;
}

.topics-list {
  background: #fff;
  border-radius: 12px;
  padding: 16px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
}

.topic-item {
  display: flex;
  align-items: center;
  padding: 12px;
  border-radius: 8px;
  transition: background 0.3s ease;

  &:hover {
    background: rgba(64, 128, 255, 0.05);
  }

  &.top-three .topic-rank {
    background: linear-gradient(135deg, #ff6b6b, #feca57);
    color: #fff;
  }
}

.topic-rank {
  width: 24px;
  height: 24px;
  border-radius: 50%;
  background: #f0f2f5;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  font-weight: 600;
  color: #909399;
  margin-right: 12px;
}

.topic-name {
  font-size: 14px;
  color: #606266;
}
</style>