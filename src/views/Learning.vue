<template>
  <div class="learning-center-page">
    <NavBar />
    <div class="page-container">
      <!-- 页面头部 -->
      <div class="page-header">
        <div class="header-content">
          <h1>学习中心</h1>
          <p>基于您的学习画像，定制专属学习路径</p>
        </div>
        <div class="header-actions">
          <button class="action-btn primary" @click="refreshData">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M21 12a9 9 0 0 1-9 9m9-9a9 9 0 0 0-9-9m9 9H3"/>
            </svg>
            刷新数据
          </button>
        </div>
      </div>

      <!-- 学习进度概览 -->
      <div class="progress-overview">
        <div class="progress-ring-card">
          <div class="ring-container">
            <svg viewBox="0 0 100 100">
              <circle cx="50" cy="50" r="45" fill="none" stroke="#e4e7ed" stroke-width="10"/>
              <circle cx="50" cy="50" r="45" fill="none" stroke="url(#progressGradient)" stroke-width="10" stroke-linecap="round"
                :stroke-dasharray="circumference" :stroke-dashoffset="progressOffset"/>
              <defs>
                <linearGradient id="progressGradient" x1="0%" y1="0%" x2="100%" y2="0%">
                  <stop offset="0%" stop-color="#4080ff"/>
                  <stop offset="100%" stop-color="#67c23a"/>
                </linearGradient>
              </defs>
            </svg>
            <div class="ring-value">
              <span class="value">{{ overallProgress }}%</span>
              <span class="label">总进度</span>
            </div>
          </div>
        </div>
        
        <div class="stats-grid">
          <div class="stat-card">
            <div class="stat-icon blue">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M13 10V3L4 14h7v7l9-11h-7z"/>
              </svg>
            </div>
            <div class="stat-content">
              <span class="stat-value">{{ completedNodes }}</span>
              <span class="stat-label">已完成节点</span>
            </div>
          </div>
          
          <div class="stat-card">
            <div class="stat-icon green">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8l-6-6z"/>
              </svg>
            </div>
            <div class="stat-content">
              <span class="stat-value">{{ totalResources }}</span>
              <span class="stat-label">学习资源</span>
            </div>
          </div>
          
          <div class="stat-card">
            <div class="stat-icon orange">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <circle cx="12" cy="12" r="10"/>
                <path d="M12 6v6l4 2"/>
              </svg>
            </div>
            <div class="stat-content">
              <span class="stat-value">{{ formatTime(totalTimeSpent) }}</span>
              <span class="stat-label">累计时长</span>
            </div>
          </div>
        </div>
      </div>

      <!-- 学习路径时间线 -->
      <div class="learning-path-section">
        <div class="section-header">
          <h2>学习路径</h2>
          <div class="path-selector" v-if="allPaths.length > 0">
            <select v-model="selectedPathId" @change="loadPathDetail">
              <option v-for="path in allPaths" :key="path.id" :value="path.id">
                {{ path.name }} ({{ path.progress }}%)
              </option>
            </select>
          </div>
        </div>

        <!-- 时间线视图 -->
        <div class="timeline-container" v-if="currentPathNodes.length > 0">
          <div class="timeline">
            <div 
              v-for="(node, index) in currentPathNodes" 
              :key="node.id"
              class="timeline-item"
              :class="node.progress_status"
            >
              <div class="timeline-marker">
                <div class="marker-icon" v-if="node.progress_status === 'completed'">
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3">
                    <path d="M5 13l4 4L19 7"/>
                  </svg>
                </div>
                <div class="marker-number" v-else>{{ index + 1 }}</div>
                <div class="timeline-line" v-if="index < currentPathNodes.length - 1"></div>
              </div>
              
              <div class="timeline-content">
                <div class="node-card" @click="toggleNodeExpand(node.id)">
                  <div class="node-header">
                    <div class="node-title">
                      <h3>{{ node.title }}</h3>
                      <div class="node-badges">
                        <span class="badge difficulty" :class="node.difficulty">{{ getDifficultyLabel(node.difficulty) }}</span>
                        <span class="badge status" :class="node.progress_status">{{ getStatusLabel(node.progress_status) }}</span>
                      </div>
                    </div>
                    <div class="expand-icon" :class="{ expanded: expandedNodes.includes(node.id) }">
                      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <path d="M6 9l6 6 6-6"/>
                      </svg>
                    </div>
                  </div>
                  
                  <p class="node-description">{{ node.description }}</p>
                  
                  <div class="node-meta">
                    <span class="meta-item">
                      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <circle cx="12" cy="12" r="10"/>
                        <path d="M12 6v6l4 2"/>
                      </svg>
                      {{ node.estimated_time }}分钟
                    </span>
                    <span class="meta-item" v-if="node.resource">
                      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8l-6-6z"/>
                      </svg>
                      {{ node.resource_type || '文档' }}
                    </span>
                  </div>
                  
                  <!-- 学习进度条 -->
                  <div class="progress-section">
                    <div class="progress-bar">
                      <div class="progress-fill" :style="{ width: node.progress + '%' }"></div>
                    </div>
                    <span class="progress-text">{{ node.progress }}%</span>
                  </div>
                  
                  <!-- 展开的资源详情 -->
                  <div class="resource-detail" v-if="expandedNodes.includes(node.id) && node.resource">
                    <div class="resource-card" @click="viewResource(node.resource)">
                      <div class="resource-info">
                        <h4>{{ node.resource.title || '配套学习资源' }}</h4>
                        <p>{{ getResourceDescription(node) }}</p>
                      </div>
                      <div class="resource-actions">
                        <button class="resource-btn" @click.stop="startLearning(node)">
                          {{ node.progress_status === 'completed' ? '复习' : '开始学习' }}
                        </button>
                      </div>
                    </div>
                    
                    <div class="node-actions">
                      <button 
                        class="action-btn" 
                        :class="{ 'in-progress': node.progress_status === 'in_progress' }"
                        @click="updateNodeStatus(node, 'in_progress')"
                        :disabled="node.progress_status === 'completed'"
                      >
                        {{ node.progress_status === 'in_progress' ? '继续学习' : '开始学习' }}
                      </button>
                      <button 
                        class="action-btn primary"
                        @click="updateNodeStatus(node, 'completed')"
                        :disabled="node.progress_status === 'completed'"
                      >
                        标记完成
                      </button>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 空状态 -->
        <div class="empty-state" v-else-if="!loading">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M13 10V3L4 14h7v7l9-11h-7z"/>
          </svg>
          <h3>暂无学习路径</h3>
          <p>系统正在根据您的学习画像生成个性化路径</p>
          <button class="create-btn" @click="goToCreatePath">创建学习路径</button>
        </div>
      </div>

      <!-- 推荐资源区域 -->
      <div class="recommendations-section">
        <div class="section-header">
          <h2>配套学习资源</h2>
          <span class="recommend-count" v-if="recommendations.length > 0">{{ recommendations.length }} 个推荐</span>
        </div>
        
        <div class="resources-grid" v-if="recommendations.length > 0">
          <div 
            v-for="rec in recommendations" 
            :key="rec.id"
            class="resource-card-large"
            @click="viewResourceDetail(rec)"
          >
            <div class="resource-visual">
              <img :src="getResourceImage(rec)" :alt="rec.resource_title" />
              <div class="match-badge">
                <span class="match-score">{{ (rec.match_score * 100).toFixed(0) }}%</span>
                <span class="match-label">匹配</span>
              </div>
            </div>
            
            <div class="resource-content">
              <div class="content-header">
                <span class="resource-type" :class="rec.resource_type">{{ rec.resource_type }}</span>
                <span class="recommend-type">{{ getRecommendTypeLabel(rec.recommendation_type) }}</span>
              </div>
              
              <h3>{{ rec.resource_title }}</h3>
              <p>{{ rec.resource_description?.slice(0, 80) }}...</p>
              
              <div class="recommend-reason">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/>
                </svg>
                {{ rec.reason }}
              </div>
              
              <div class="resource-footer">
                <div class="interaction-stats">
                  <span class="stat">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                      <path d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"/>
                      <path d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z"/>
                    </svg>
                    {{ rec.viewed || 0 }}
                  </span>
                  <span class="stat">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                      <path d="M15 15l-2 5L9 9l11 4-5 2zm0 0l5 5"/>
                    </svg>
                    {{ rec.clicked || 0 }}
                  </span>
                </div>
                <button class="learn-btn" @click.stop="startResourceLearning(rec)">
                  {{ rec.viewed > 0 ? '继续学习' : '立即学习' }}
                </button>
              </div>
            </div>
          </div>
        </div>

        <div class="empty-resources" v-else-if="!loading">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/>
          </svg>
          <p>暂无推荐资源</p>
          <button class="refresh-btn" @click="refreshRecommendations">刷新推荐</button>
        </div>
      </div>

      <!-- 学习行为记录模态框 -->
      <div v-if="showBehaviorModal" class="modal-overlay" @click="closeBehaviorModal">
        <div class="modal-content" @click.stop>
          <div class="modal-header">
            <h3>记录学习行为</h3>
            <button class="close-btn" @click="closeBehaviorModal">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M18 6L6 18M6 6l12 12"/>
              </svg>
            </button>
          </div>
          
          <div class="modal-body">
            <div class="behavior-form">
              <div class="form-group">
                <label>行为类型</label>
                <select v-model="behaviorData.behavior_type">
                  <option value="view">浏览资源</option>
                  <option value="start">开始学习</option>
                  <option value="progress">学习进度</option>
                  <option value="complete">完成学习</option>
                </select>
              </div>
              
              <div class="form-group" v-if="behaviorData.behavior_type !== 'view'">
                <label>学习时长（分钟）</label>
                <input type="number" v-model="behaviorData.duration" placeholder="输入学习时长" />
              </div>
              
              <div class="form-group" v-if="behaviorData.behavior_type === 'complete'">
                <label>完成评分（0-100）</label>
                <input type="number" v-model="behaviorData.score" placeholder="输入评分" min="0" max="100" />
              </div>
              
              <div class="form-group">
                <label>学习进度（%）</label>
                <input type="number" v-model="behaviorData.progress" placeholder="输入进度" min="0" max="100" />
              </div>
            </div>
          </div>
          
          <div class="modal-footer">
            <button class="modal-btn" @click="closeBehaviorModal">取消</button>
            <button class="modal-btn primary" @click="submitBehavior">提交记录</button>
          </div>
        </div>
      </div>

      <!-- 加载状态 -->
      <div v-if="loading" class="loading-overlay">
        <div class="loading-spinner"></div>
        <p>加载中...</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import NavBar from '../components/NavBar.vue'
import { request } from '../utils/axios'

const router = useRouter()

// 状态变量
const loading = ref(false)
const allPaths = ref([])
const selectedPathId = ref(null)
const currentPathNodes = ref([])
const recommendations = ref([])
const expandedNodes = ref([])

// 统计数据
const overallProgress = ref(0)
const completedNodes = ref(0)
const totalResources = ref(0)
const totalTimeSpent = ref(0)

// 行为记录模态框
const showBehaviorModal = ref(false)
const currentResourceId = ref(null)
const behaviorData = ref({
  behavior_type: 'view',
  duration: 0,
  score: null,
  progress: 0
})

// 计算属性
const circumference = 2 * Math.PI * 45
const progressOffset = computed(() => circumference - (overallProgress.value / 100) * circumference)

// 格式化时间
const formatTime = (minutes) => {
  if (!minutes) return '0分钟'
  const hours = Math.floor(minutes / 60)
  const mins = minutes % 60
  if (hours > 0) {
    return `${hours}小时${mins > 0 ? mins + '分钟' : ''}`
  }
  return `${mins}分钟`
}

// 获取难度标签
const getDifficultyLabel = (difficulty) => {
  const labels = { easy: '简单', medium: '中等', hard: '困难' }
  return labels[difficulty] || difficulty
}

// 获取状态标签
const getStatusLabel = (status) => {
  const labels = { not_started: '未开始', in_progress: '进行中', completed: '已完成' }
  return labels[status] || status
}

// 获取推荐类型标签
const getRecommendTypeLabel = (type) => {
  const labels = { personalized: '个性化推荐', weak_point: '薄弱点强化', review: '复习巩固' }
  return labels[type] || type
}

// 获取资源描述
const getResourceDescription = (node) => {
  if (!node.resource) return '查看配套学习资料'
  return `${node.resource.type || '文档'}类型资源，支持在线学习`
}

// 获取资源图片
const getResourceImage = (rec) => {
  const prompts = {
    document: 'learning%20document%20books%20study',
    video: 'video%20tutorial%20online%20learning',
    exercise: 'practice%20exercises%20homework',
    code: 'programming%20code%20development'
  }
  const prompt = prompts[rec.resource_type] || 'learning%20education'
  return `https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=${prompt}&image_size=landscape_4_3`
}

// 加载所有路径
const loadAllPaths = async () => {
  try {
    const res = await request.get('/api/path/student/1')
    if (res.code === 200) {
      allPaths.value = res.data.paths || []
      if (allPaths.value.length > 0 && !selectedPathId.value) {
        selectedPathId.value = allPaths.value[0].id
        await loadPathDetail()
      }
    }
  } catch (error) {
    console.error('加载路径失败:', error)
  }
}

// 加载路径详情
const loadPathDetail = async () => {
  if (!selectedPathId.value) return
  
  loading.value = true
  try {
    const res = await request.get(`/api/path/${selectedPathId.value}`, { student_id: 1 })
    if (res.code === 200) {
      currentPathNodes.value = res.data.nodes || []
      overallProgress.value = res.data.path.progress || 0
      completedNodes.value = res.data.path.completed_nodes || 0
      totalResources.value = res.data.path.total_nodes || 0
    }
  } catch (error) {
    console.error('加载路径详情失败:', error)
  } finally {
    loading.value = false
  }
}

// 加载推荐资源
const loadRecommendations = async () => {
  try {
    const res = await request.get('/api/path/recommendations/1')
    if (res.code === 200) {
      recommendations.value = res.data.recommendations || []
    }
  } catch (error) {
    console.error('加载推荐失败:', error)
  }
}

// 加载学习进度
const loadProgress = async () => {
  try {
    const res = await request.get('/api/path/progress/1')
    if (res.code === 200) {
      overallProgress.value = res.data.overall_progress || 0
      totalTimeSpent.value = res.data.total_time_spent || 0
    }
  } catch (error) {
    console.error('加载进度失败:', error)
  }
}

// 刷新数据
const refreshData = async () => {
  await Promise.all([
    loadAllPaths(),
    loadRecommendations(),
    loadProgress()
  ])
}

// 刷新推荐
const refreshRecommendations = async () => {
  try {
    await request.post('/api/path/recommendations/1/refresh')
    await loadRecommendations()
  } catch (error) {
    console.error('刷新推荐失败:', error)
  }
}

// 展开/收起节点
const toggleNodeExpand = (nodeId) => {
  const index = expandedNodes.value.indexOf(nodeId)
  if (index > -1) {
    expandedNodes.value.splice(index, 1)
  } else {
    expandedNodes.value.push(nodeId)
  }
}

// 更新节点状态
const updateNodeStatus = async (node, status) => {
  const progress = status === 'completed' ? 100 : 50
  const timeSpent = status === 'completed' ? node.estimated_time || 30 : 30
  
  try {
    const res = await request.put(`/api/path/${selectedPathId.value}/node/${node.id}/progress`, {
      student_id: 1,
      progress,
      status,
      time_spent: timeSpent
    })
    
    if (res.code === 200) {
      node.progress = progress
      node.progress_status = status
      await loadProgress()
      await loadRecommendations()
    }
  } catch (error) {
    console.error('更新状态失败:', error)
  }
}

// 开始学习
const startLearning = (node) => {
  if (!expandedNodes.value.includes(node.id)) {
    expandedNodes.value.push(node.id)
  }
  currentResourceId.value = node.resource?.id || node.resource_id
  showBehaviorModal.value = true
  behaviorData.value.behavior_type = 'start'
}

// 查看资源
const viewResource = (resource) => {
  console.log('查看资源:', resource)
}

// 查看资源详情
const viewResourceDetail = (rec) => {
  currentResourceId.value = rec.resource_id
  showBehaviorModal.value = true
  behaviorData.value.behavior_type = 'view'
  behaviorData.value.progress = 10
}

// 开始资源学习
const startResourceLearning = (rec) => {
  currentResourceId.value = rec.resource_id
  showBehaviorModal.value = true
  behaviorData.value.behavior_type = 'start'
}

// 提交学习行为
const submitBehavior = async () => {
  if (!currentResourceId.value) return
  
  try {
    const res = await request.post(`/api/path/behavior?student_id=1`, {
      resource_id: currentResourceId.value,
      behavior_type: behaviorData.value.behavior_type,
      duration: behaviorData.value.duration,
      progress: behaviorData.value.progress,
      score: behaviorData.value.score
    })
    
    if (res.code === 200) {
      await loadProgress()
      await loadRecommendations()
      closeBehaviorModal()
    }
  } catch (error) {
    console.error('提交行为失败:', error)
  }
}

// 关闭模态框
const closeBehaviorModal = () => {
  showBehaviorModal.value = false
  currentResourceId.value = null
  behaviorData.value = {
    behavior_type: 'view',
    duration: 0,
    score: null,
    progress: 0
  }
}

// 跳转到创建路径页面
const goToCreatePath = () => {
  router.push('/learning-path')
}

// 组件挂载时加载数据
onMounted(() => {
  refreshData()
})
</script>

<style scoped>
.learning-center-page {
  min-height: 100vh;
  background: linear-gradient(135deg, #f5f7fa 0%, #e4e8f0 100%);
}

.page-container {
  padding-top: 80px;
  max-width: 1400px;
  margin: 0 auto;
  padding-left: 24px;
  padding-right: 24px;
  padding-bottom: 60px;
}

/* 页面头部 */
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 32px;
}

.header-content h1 {
  font-size: 32px;
  font-weight: 700;
  color: #303133;
  margin-bottom: 8px;
}

.header-content p {
  font-size: 16px;
  color: #909399;
}

.action-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 20px;
  background: #fff;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  font-size: 14px;
  cursor: pointer;
  transition: all 0.3s;
}

.action-btn svg {
  width: 16px;
  height: 16px;
}

.action-btn.primary {
  background: linear-gradient(135deg, #4080ff, #67c23a);
  color: #fff;
  border: none;
}

.action-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

/* 学习进度概览 */
.progress-overview {
  display: flex;
  gap: 24px;
  margin-bottom: 32px;
}

.progress-ring-card {
  flex-shrink: 0;
  background: #fff;
  border-radius: 16px;
  padding: 24px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.06);
}

.ring-container {
  position: relative;
  width: 140px;
  height: 140px;
}

.ring-container svg {
  width: 100%;
  height: 100%;
  transform: rotate(-90deg);
}

.ring-value {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  text-align: center;
}

.ring-value .value {
  display: block;
  font-size: 28px;
  font-weight: 700;
  color: #4080ff;
}

.ring-value .label {
  font-size: 12px;
  color: #909399;
}

.stats-grid {
  flex: 1;
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}

.stat-card {
  background: #fff;
  border-radius: 12px;
  padding: 20px;
  display: flex;
  align-items: center;
  gap: 16px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.06);
}

.stat-icon {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.stat-icon svg {
  width: 24px;
  height: 24px;
}

.stat-icon.blue {
  background: rgba(64, 128, 255, 0.1);
  color: #4080ff;
}

.stat-icon.green {
  background: rgba(103, 194, 58, 0.1);
  color: #67c23a;
}

.stat-icon.orange {
  background: rgba(230, 162, 60, 0.1);
  color: #e6a23c;
}

.stat-content {
  display: flex;
  flex-direction: column;
}

.stat-value {
  font-size: 24px;
  font-weight: 700;
  color: #303133;
}

.stat-label {
  font-size: 13px;
  color: #909399;
}

/* 区域头部 */
.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.section-header h2 {
  font-size: 20px;
  font-weight: 600;
  color: #303133;
}

.path-selector select {
  padding: 8px 16px;
  border: 1px solid #e4e7ed;
  border-radius: 6px;
  font-size: 14px;
  outline: none;
}

.path-selector select:focus {
  border-color: #4080ff;
}

/* 学习路径区域 */
.learning-path-section {
  background: #fff;
  border-radius: 16px;
  padding: 24px;
  margin-bottom: 32px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.06);
}

/* 时间线 */
.timeline-container {
  padding: 20px 0;
}

.timeline {
  position: relative;
}

.timeline-item {
  display: flex;
  gap: 24px;
  position: relative;
}

.timeline-marker {
  display: flex;
  flex-direction: column;
  align-items: center;
  flex-shrink: 0;
}

.marker-icon, .marker-number {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  font-weight: 600;
  z-index: 1;
  background: #e4e7ed;
  color: #fff;
}

.timeline-item.completed .marker-icon {
  background: linear-gradient(135deg, #67c23a, #95d475);
}

.timeline-item.in_progress .marker-icon,
.timeline-item.in_progress .marker-number {
  background: linear-gradient(135deg, #4080ff, #66b3ff);
  box-shadow: 0 0 0 4px rgba(64, 128, 255, 0.2);
}

.marker-icon svg {
  width: 20px;
  height: 20px;
}

.timeline-line {
  width: 3px;
  flex: 1;
  background: linear-gradient(to bottom, #e4e7ed, #c0c4cc);
  margin: 8px 0;
  min-height: 40px;
}

.timeline-item.completed .timeline-line {
  background: linear-gradient(to bottom, #67c23a, #c0c4cc);
}

.timeline-item.in_progress .timeline-line {
  background: linear-gradient(to bottom, #4080ff, #e4e7ed);
}

.timeline-content {
  flex: 1;
  padding-bottom: 24px;
}

.node-card {
  background: #fafafa;
  border-radius: 12px;
  padding: 20px;
  cursor: pointer;
  transition: all 0.3s;
  border-left: 4px solid #c0c4cc;
}

.timeline-item.completed .node-card {
  border-color: #67c23a;
  background: rgba(103, 194, 58, 0.05);
}

.timeline-item.in_progress .node-card {
  border-color: #4080ff;
  background: rgba(64, 128, 255, 0.05);
}

.node-card:hover {
  transform: translateX(4px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
}

.node-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 12px;
}

.node-title h3 {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 8px;
}

.node-badges {
  display: flex;
  gap: 8px;
}

.badge {
  padding: 3px 10px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 500;
}

.badge.difficulty.easy { background: #ecfdf5; color: #059669; }
.badge.difficulty.medium { background: #fef3c7; color: #d97706; }
.badge.difficulty.hard { background: #fef2f2; color: #dc2626; }

.badge.status.not_started { background: #f3f4f6; color: #6b7280; }
.badge.status.in_progress { background: #dbeafe; color: #2563eb; }
.badge.status.completed { background: #dcfce7; color: #16a34a; }

.expand-icon {
  color: #c0c4cc;
  transition: transform 0.3s;
}

.expand-icon.expanded {
  transform: rotate(180deg);
}

.expand-icon svg {
  width: 20px;
  height: 20px;
}

.node-description {
  font-size: 14px;
  color: #606266;
  margin-bottom: 12px;
}

.node-meta {
  display: flex;
  gap: 16px;
  margin-bottom: 12px;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  color: #909399;
}

.meta-item svg {
  width: 14px;
  height: 14px;
}

.progress-section {
  display: flex;
  align-items: center;
  gap: 12px;
}

.progress-bar {
  flex: 1;
  height: 6px;
  background: #e4e7ed;
  border-radius: 3px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, #4080ff, #67c23a);
  border-radius: 3px;
  transition: width 0.3s;
}

.progress-text {
  font-size: 13px;
  font-weight: 600;
  color: #4080ff;
  min-width: 40px;
}

/* 资源详情 */
.resource-detail {
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid #f2f6fc;
}

.resource-card {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: #fff;
  border-radius: 8px;
  padding: 16px;
  margin-bottom: 12px;
  cursor: pointer;
  transition: all 0.3s;
}

.resource-card:hover {
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.resource-info h4 {
  font-size: 14px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 4px;
}

.resource-info p {
  font-size: 13px;
  color: #909399;
}

.resource-btn {
  padding: 8px 16px;
  background: #4080ff;
  color: #fff;
  border: none;
  border-radius: 6px;
  font-size: 13px;
  cursor: pointer;
}

.node-actions {
  display: flex;
  gap: 12px;
}

.node-actions .action-btn {
  flex: 1;
  justify-content: center;
}

.node-actions .action-btn.in-progress {
  background: rgba(64, 128, 255, 0.1);
  border-color: #4080ff;
  color: #4080ff;
}

/* 推荐资源区域 */
.recommendations-section {
  background: #fff;
  border-radius: 16px;
  padding: 24px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.06);
}

.recommend-count {
  font-size: 14px;
  color: #909399;
}

.resources-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 20px;
}

.resource-card-large {
  background: #fafafa;
  border-radius: 12px;
  overflow: hidden;
  cursor: pointer;
  transition: all 0.3s;
}

.resource-card-large:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
}

.resource-visual {
  position: relative;
  height: 160px;
  overflow: hidden;
}

.resource-visual img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.match-badge {
  position: absolute;
  top: 12px;
  right: 12px;
  background: rgba(64, 128, 255, 0.9);
  color: #fff;
  padding: 6px 12px;
  border-radius: 20px;
  text-align: center;
}

.match-score {
  display: block;
  font-size: 16px;
  font-weight: 700;
}

.match-label {
  font-size: 11px;
  opacity: 0.9;
}

.resource-content {
  padding: 16px;
}

.content-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.resource-type {
  padding: 3px 10px;
  background: rgba(64, 128, 255, 0.1);
  color: #4080ff;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 500;
}

.recommend-type {
  font-size: 12px;
  color: #909399;
}

.resource-content h3 {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 8px;
}

.resource-content p {
  font-size: 13px;
  color: #606266;
  margin-bottom: 12px;
  line-height: 1.5;
}

.recommend-reason {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 12px;
  background: #fff;
  border-radius: 6px;
  font-size: 12px;
  color: #606266;
  margin-bottom: 12px;
}

.recommend-reason svg {
  width: 14px;
  height: 14px;
  color: #f59e0b;
  flex-shrink: 0;
}

.resource-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.interaction-stats {
  display: flex;
  gap: 12px;
}

.interaction-stats .stat {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
  color: #909399;
}

.interaction-stats svg {
  width: 14px;
  height: 14px;
}

.learn-btn {
  padding: 8px 20px;
  background: linear-gradient(135deg, #4080ff, #67c23a);
  color: #fff;
  border: none;
  border-radius: 6px;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: opacity 0.3s;
}

.learn-btn:hover {
  opacity: 0.9;
}

/* 空状态 */
.empty-state, .empty-resources {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 60px 20px;
  text-align: center;
}

.empty-state svg, .empty-resources svg {
  width: 80px;
  height: 80px;
  color: #c0c4cc;
  margin-bottom: 16px;
}

.empty-state h3 {
  font-size: 18px;
  color: #303133;
  margin-bottom: 8px;
}

.empty-state p, .empty-resources p {
  font-size: 14px;
  color: #909399;
  margin-bottom: 20px;
}

.create-btn, .refresh-btn {
  padding: 12px 28px;
  background: linear-gradient(135deg, #4080ff, #67c23a);
  color: #fff;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
}

/* 模态框 */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  padding: 24px;
}

.modal-content {
  background: #fff;
  border-radius: 16px;
  width: 100%;
  max-width: 480px;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 24px;
  border-bottom: 1px solid #f2f6fc;
}

.modal-header h3 {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.close-btn {
  width: 32px;
  height: 32px;
  border: none;
  background: #f5f7fa;
  border-radius: 8px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
}

.close-btn svg {
  width: 16px;
  height: 16px;
  color: #909399;
}

.modal-body {
  padding: 24px;
}

.behavior-form .form-group {
  margin-bottom: 20px;
}

.form-group label {
  display: block;
  font-size: 13px;
  font-weight: 500;
  color: #606266;
  margin-bottom: 8px;
}

.form-group input,
.form-group select {
  width: 100%;
  padding: 12px;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  font-size: 14px;
  outline: none;
}

.form-group input:focus,
.form-group select:focus {
  border-color: #4080ff;
}

.modal-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  padding: 20px 24px;
  border-top: 1px solid #f2f6fc;
}

.modal-btn {
  padding: 12px 24px;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  cursor: pointer;
}

.modal-btn.primary {
  background: linear-gradient(135deg, #4080ff, #67c23a);
  color: #fff;
}

/* 加载状态 */
.loading-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(255, 255, 255, 0.9);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  z-index: 999;
}

.loading-spinner {
  width: 48px;
  height: 48px;
  border: 4px solid #e4e7ed;
  border-top-color: #4080ff;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.loading-overlay p {
  margin-top: 16px;
  font-size: 14px;
  color: #606266;
}

/* 响应式 */
@media (max-width: 1024px) {
  .progress-overview {
    flex-direction: column;
  }
  
  .stats-grid {
    grid-template-columns: 1fr;
  }
  
  .resources-grid {
    grid-template-columns: 1fr;
  }
}
</style>
