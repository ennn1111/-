<template>
  <div class="learning-path-page">
    <NavBar />
    <div class="page-container">
      <div class="page-header">
        <h1>学习路径规划</h1>
        <p>根据您的学习画像，为您定制个性化学习路径</p>
      </div>

      <div class="progress-overview">
        <div class="progress-card">
          <div class="progress-ring">
            <svg viewBox="0 0 100 100">
              <circle cx="50" cy="50" r="45" fill="none" stroke="#e4e7ed" stroke-width="8"/>
              <circle cx="50" cy="50" r="45" fill="none" stroke="url(#progressGradient)" stroke-width="8" stroke-linecap="round" :stroke-dasharray="circumference" :stroke-dashoffset="progressOffset"/>
              <defs>
                <linearGradient id="progressGradient" x1="0%" y1="0%" x2="100%" y2="0%">
                  <stop offset="0%" stop-color="#4080ff"/>
                  <stop offset="100%" stop-color="#67c23a"/>
                </linearGradient>
              </defs>
            </svg>
            <div class="progress-value">{{ overallProgress }}%</div>
          </div>
          <div class="progress-label">总体进度</div>
        </div>
        
        <div class="stats-row">
          <div class="stat-item">
            <span class="stat-value">{{ completedResources }}</span>
            <span class="stat-label">已完成资源</span>
          </div>
          <div class="stat-item">
            <span class="stat-value">{{ formatTime(totalTimeSpent) }}</span>
            <span class="stat-label">累计学习时长</span>
          </div>
          <div class="stat-item">
            <span class="stat-value">{{ paths.length }}</span>
            <span class="stat-label">学习路径</span>
          </div>
        </div>
      </div>

      <div class="action-bar">
        <button class="primary-btn" @click="createPath">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M12 4v16m8-8H4"/>
          </svg>
          创建学习路径
        </button>
        <button class="secondary-btn" @click="refreshRecommendations">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M21 12a9 9 0 0 1-9 9m9-9a9 9 0 0 0-9-9m9 9H3"/>
          </svg>
          刷新推荐
        </button>
      </div>

      <div class="main-content">
        <div class="left-panel">
          <div class="panel-header">
            <h2>我的学习路径</h2>
          </div>
          
          <div class="paths-list">
            <div 
              v-for="path in paths" 
              :key="path.id" 
              class="path-card"
              :class="{ active: selectedPath?.id === path.id }"
              @click="selectPath(path)"
            >
              <div class="path-header">
                <div class="path-info">
                  <h3>{{ path.name }}</h3>
                  <p>{{ path.description }}</p>
                </div>
                <div class="path-progress">
                  <div class="mini-progress-bar">
                    <div class="mini-progress-fill" :style="{ width: path.progress + '%' }"></div>
                  </div>
                  <span>{{ path.progress }}%</span>
                </div>
              </div>
              <div class="path-stats">
                <span>{{ path.completed_nodes }}/{{ path.total_nodes }} 节点</span>
                <span>创建于 {{ formatDate(path.created_at) }}</span>
              </div>
            </div>
          </div>

          <div v-if="paths.length === 0" class="empty-state">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M13 10V3L4 14h7v7l9-11h-7z"/>
            </svg>
            <p>暂无学习路径</p>
            <button class="empty-action" @click="createPath">创建第一个学习路径</button>
          </div>
        </div>

        <div class="right-panel">
          <div v-if="selectedPath" class="path-detail">
            <div class="panel-header">
              <h2>{{ selectedPath.name }}</h2>
              <div class="path-progress-badge">{{ selectedPath.progress }}%</div>
            </div>
            
            <div class="path-description">{{ selectedPath.description }}</div>
            
            <div class="nodes-section">
              <h3>学习节点</h3>
              <div class="nodes-list">
                <div 
                  v-for="node in selectedNodes" 
                  :key="node.id" 
                  class="node-card"
                  :class="node.progress_status"
                >
                  <div class="node-header">
                    <div class="node-order">{{ node.node_order }}</div>
                    <div class="node-info">
                      <h4>{{ node.title }}</h4>
                      <div class="node-meta">
                        <span class="difficulty" :class="node.difficulty">{{ node.difficulty }}</span>
                        <span class="estimated-time">⏱️ {{ node.estimated_time }}分钟</span>
                      </div>
                    </div>
                    <div class="node-status">
                      <span :class="node.progress_status">{{ getStatusLabel(node.progress_status) }}</span>
                    </div>
                  </div>
                  
                  <p class="node-description">{{ node.description }}</p>
                  
                  <div v-if="node.resource" class="resource-link" @click="goToResource(node.resource)">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                      <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8l-6-6z"/>
                    </svg>
                    <span>{{ node.resource.title }}</span>
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                      <path d="M9 5l7 7-7 7"/>
                    </svg>
                  </div>
                  
                  <div class="node-progress-bar">
                    <div class="progress-track">
                      <div class="progress-fill" :style="{ width: node.progress + '%' }"></div>
                    </div>
                    <span>{{ node.progress }}%</span>
                  </div>
                  
                  <div class="node-actions">
                    <button 
                      class="action-btn"
                      @click="markNodeProgress(node, 'in_progress')"
                      :disabled="node.progress_status === 'completed'"
                    >
                      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <path d="M12 6v6m0 0v6m0-6h6m-6 0H6"/>
                      </svg>
                      {{ node.progress_status === 'in_progress' ? '继续学习' : '开始学习' }}
                    </button>
                    <button 
                      class="action-btn primary"
                      @click="markNodeProgress(node, 'completed')"
                      :disabled="node.progress_status === 'completed'"
                    >
                      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <path d="M5 13l4 4L19 7"/>
                      </svg>
                      标记完成
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <div v-else class="recommendations-section">
            <div class="panel-header">
              <h2>为您推荐</h2>
              <span class="recommend-count">{{ recommendations.length }}个资源</span>
            </div>
            
            <div class="recommendations-list">
              <div 
                v-for="rec in recommendations" 
                :key="rec.id" 
                class="recommendation-card"
              >
                <div class="recommend-header">
                  <div class="match-score">匹配度 {{ (rec.match_score * 100).toFixed(0) }}%</div>
                  <span class="recommend-type">{{ rec.recommendation_type }}</span>
                </div>
                <h3 @click="goToResourceDetail(rec)">{{ rec.resource_title }}</h3>
                <p>{{ rec.resource_description?.slice(0, 100) }}...</p>
                <div class="recommend-reason">{{ rec.reason }}</div>
                <div class="recommend-actions">
                  <button class="action-btn" @click="goToResourceDetail(rec)">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                      <path d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"/>
                      <path d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z"/>
                    </svg>
                    查看详情
                  </button>
                  <button class="action-btn secondary" @click="provideFeedback(rec)">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                      <path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"/>
                    </svg>
                    {{ rec.feedback_score ? '已评分' : '评分' }}
                  </button>
                </div>
              </div>
            </div>

            <div v-if="recommendations.length === 0" class="empty-state">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253"/>
              </svg>
              <p>暂无推荐资源</p>
              <button class="empty-action" @click="refreshRecommendations">获取推荐</button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div v-if="showCreateModal" class="modal-overlay" @click="closeCreateModal">
      <div class="modal-content" @click.stop>
        <div class="modal-header">
          <h3>创建学习路径</h3>
          <button class="close-btn" @click="closeCreateModal">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M18 6L6 18M6 6l12 12"/>
            </svg>
          </button>
        </div>
        <div class="modal-body">
          <div class="form-group">
            <label>学习主题（用逗号分隔）</label>
            <input type="text" v-model="newPathTopics" placeholder="例如：机器学习, 深度学习, Python" />
          </div>
          <div class="form-group">
            <label>目标难度</label>
            <select v-model="newPathDifficulty">
              <option value="easy">简单</option>
              <option value="medium">中等</option>
              <option value="hard">困难</option>
            </select>
          </div>
        </div>
        <div class="modal-footer">
          <button class="modal-btn" @click="closeCreateModal">取消</button>
          <button class="modal-btn primary" @click="submitCreatePath">创建路径</button>
        </div>
      </div>
    </div>

    <div v-if="showFeedbackModal" class="modal-overlay" @click="closeFeedbackModal">
      <div class="modal-content small" @click.stop>
        <div class="modal-header">
          <h3>评价推荐资源</h3>
          <button class="close-btn" @click="closeFeedbackModal">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M18 6L6 18M6 6l12 12"/>
            </svg>
          </button>
        </div>
        <div class="modal-body">
          <div class="rating-stars">
            <button 
              v-for="star in 5" 
              :key="star"
              class="star-btn"
              :class="{ active: feedbackRating >= star }"
              @click="feedbackRating = star"
            >
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/>
              </svg>
            </button>
          </div>
          <textarea v-model="feedbackText" placeholder="请输入您的反馈意见（可选）"></textarea>
        </div>
        <div class="modal-footer">
          <button class="modal-btn" @click="closeFeedbackModal">取消</button>
          <button class="modal-btn primary" @click="submitFeedback">提交反馈</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import NavBar from '../components/NavBar.vue'
import { request } from '../utils/axios'

const paths = ref([])
const selectedPath = ref(null)
const selectedNodes = ref([])
const recommendations = ref([])
const overallProgress = ref(0)
const completedResources = ref(0)
const totalTimeSpent = ref(0)

const showCreateModal = ref(false)
const newPathTopics = ref('')
const newPathDifficulty = ref('medium')

const showFeedbackModal = ref(false)
const currentRecommendation = ref(null)
const feedbackRating = ref(0)
const feedbackText = ref('')

const circumference = 2 * Math.PI * 45
const progressOffset = computed(() => circumference - (overallProgress.value / 100) * circumference)

const formatTime = (minutes) => {
  const hours = Math.floor(minutes / 60)
  const mins = minutes % 60
  if (hours > 0) {
    return `${hours}小时${mins}分钟`
  }
  return `${mins}分钟`
}

const formatDate = (dateStr) => {
  const date = new Date(dateStr)
  return `${date.getMonth() + 1}/${date.getDate()}`
}

const getStatusLabel = (status) => {
  const labels = {
    not_started: '未开始',
    in_progress: '进行中',
    completed: '已完成'
  }
  return labels[status] || status
}

const loadPaths = async () => {
  const res = await request.get('/api/path/student/1')
  if (res.code === 200) {
    paths.value = res.data.paths || []
  }
}

const loadProgress = async () => {
  const res = await request.get('/api/path/progress/1')
  if (res.code === 200) {
    overallProgress.value = res.data.overall_progress || 0
    completedResources.value = res.data.completed_resources || 0
    totalTimeSpent.value = res.data.total_time_spent || 0
  }
}

const loadRecommendations = async () => {
  const res = await request.get('/api/path/recommendations/1')
  if (res.code === 200) {
    recommendations.value = res.data.recommendations || []
  }
}

const selectPath = async (path) => {
  selectedPath.value = path
  const res = await request.get(`/api/path/${path.id}`, { student_id: 1 })
  if (res.code === 200) {
    selectedNodes.value = res.data.nodes || []
  }
}

const markNodeProgress = async (node, status) => {
  const progress = status === 'completed' ? 100 : node.progress || 50
  const res = await request.put(`/api/path/${selectedPath.value.id}/node/${node.id}/progress`, {
    student_id: 1,
    progress,
    status,
    time_spent: 30
  })
  if (res.code === 200) {
    node.progress = progress
    node.progress_status = status
    await loadProgress()
    await loadRecommendations()
  }
}

const createPath = () => {
  showCreateModal.value = true
}

const closeCreateModal = () => {
  showCreateModal.value = false
  newPathTopics.value = ''
  newPathDifficulty.value = 'medium'
}

const submitCreatePath = async () => {
  const topics = newPathTopics.value.split(',').map(t => t.trim()).filter(t => t)
  const res = await request.post('/api/path/plan', {
    student_id: 1,
    topics: topics.length > 0 ? topics : undefined,
    target_difficulty: newPathDifficulty.value
  })
  if (res.code === 200) {
    await loadPaths()
    closeCreateModal()
  }
}

const refreshRecommendations = async () => {
  await request.post('/api/path/recommendations/1/refresh')
  await loadRecommendations()
}

const provideFeedback = (rec) => {
  currentRecommendation.value = rec
  feedbackRating.value = rec.feedback_score || 0
  feedbackText.value = ''
  showFeedbackModal.value = true
}

const closeFeedbackModal = () => {
  showFeedbackModal.value = false
  currentRecommendation.value = null
  feedbackRating.value = 0
  feedbackText.value = ''
}

const submitFeedback = async () => {
  if (!currentRecommendation.value || feedbackRating.value === 0) return
  
  const res = await request.post('/api/path/recommendations/feedback', {
    recommendation_id: currentRecommendation.value.id,
    feedback_score: feedbackRating.value,
    feedback_text: feedbackText.value
  })
  if (res.code === 200) {
    currentRecommendation.value.feedback_score = feedbackRating.value
    closeFeedbackModal()
  }
}

const goToResource = (resource) => {
  console.log('Go to resource:', resource)
}

const goToResourceDetail = (rec) => {
  console.log('View resource detail:', rec)
}

onMounted(() => {
  loadPaths()
  loadProgress()
  loadRecommendations()
})
</script>

<style scoped>
.learning-path-page { min-height: 100vh; background: linear-gradient(135deg, #f5f7fa 0%, #e4e8f0 100%); }
.page-container { padding-top: 80px; max-width: 1400px; margin: 0 auto; padding-left: 24px; padding-right: 24px; padding-bottom: 40px; }

.page-header { margin-bottom: 32px; }
.page-header h1 { font-size: 32px; font-weight: 700; color: #303133; margin-bottom: 8px; }
.page-header p { font-size: 16px; color: #909399; }

.progress-overview { display: flex; gap: 24px; margin-bottom: 24px; }
.progress-card { flex-shrink: 0; width: 180px; background: #fff; border-radius: 16px; padding: 24px; text-align: center; box-shadow: 0 4px 16px rgba(0,0,0,0.06); }
.progress-ring { position: relative; width: 100px; height: 100px; margin: 0 auto 12px; }
.progress-ring svg { width: 100%; height: 100%; transform: rotate(-90deg); }
.progress-value { position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%); font-size: 20px; font-weight: 700; color: #4080ff; }
.progress-label { font-size: 13px; color: #909399; }

.stats-row { flex: 1; display: flex; gap: 16px; }
.stat-item { flex: 1; background: #fff; border-radius: 12px; padding: 20px; text-align: center; box-shadow: 0 4px 16px rgba(0,0,0,0.06); }
.stat-value { display: block; font-size: 24px; font-weight: 700; color: #303133; margin-bottom: 4px; }
.stat-label { font-size: 13px; color: #909399; }

.action-bar { display: flex; gap: 12px; margin-bottom: 24px; }
.primary-btn, .secondary-btn { display: flex; align-items: center; gap: 8px; padding: 12px 24px; border: none; border-radius: 8px; font-size: 14px; cursor: pointer; transition: all 0.3s; }
.primary-btn { background: linear-gradient(135deg, #4080ff, #67c23a); color: #fff; box-shadow: 0 4px 12px rgba(64, 128, 255, 0.3); }
.primary-btn:hover { transform: translateY(-2px); box-shadow: 0 6px 16px rgba(64, 128, 255, 0.4); }
.secondary-btn { background: #fff; color: #606266; border: 1px solid #e4e7ed; }
.secondary-btn:hover { background: #f5f7fa; }
.primary-btn svg, .secondary-btn svg { width: 16px; height: 16px; }

.main-content { display: grid; grid-template-columns: 380px 1fr; gap: 24px; }

.left-panel, .right-panel { background: #fff; border-radius: 16px; padding: 24px; box-shadow: 0 4px 16px rgba(0,0,0,0.06); }
.panel-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
.panel-header h2 { font-size: 16px; font-weight: 600; color: #303133; }
.path-progress-badge { padding: 4px 12px; background: linear-gradient(135deg, #4080ff, #67c23a); color: #fff; border-radius: 20px; font-size: 13px; font-weight: 600; }
.recommend-count { font-size: 13px; color: #909399; }

.paths-list { display: flex; flex-direction: column; gap: 12px; max-height: 400px; overflow-y: auto; }
.path-card { background: #fafafa; border-radius: 12px; padding: 16px; cursor: pointer; transition: all 0.3s; border: 2px solid transparent; }
.path-card:hover { background: #f0f5ff; }
.path-card.active { background: rgba(64, 128, 255, 0.1); border-color: #4080ff; }
.path-header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 12px; }
.path-info h3 { font-size: 15px; font-weight: 600; color: #303133; margin-bottom: 4px; }
.path-info p { font-size: 12px; color: #909399; }
.path-progress { display: flex; align-items: center; gap: 8px; }
.mini-progress-bar { width: 60px; height: 6px; background: #e4e7ed; border-radius: 3px; overflow: hidden; }
.mini-progress-fill { height: 100%; background: linear-gradient(90deg, #4080ff, #67c23a); }
.path-progress span { font-size: 13px; font-weight: 600; color: #4080ff; }
.path-stats { display: flex; gap: 16px; font-size: 12px; color: #909399; }

.empty-state { display: flex; flex-direction: column; align-items: center; padding: 40px 20px; color: #c0c4cc; }
.empty-state svg { width: 64px; height: 64px; margin-bottom: 12px; }
.empty-state p { font-size: 14px; margin-bottom: 16px; }
.empty-action { padding: 10px 24px; background: linear-gradient(135deg, #4080ff, #67c23a); color: #fff; border: none; border-radius: 8px; font-size: 14px; cursor: pointer; }

.path-detail { height: 100%; }
.path-description { font-size: 14px; color: #606266; margin-bottom: 24px; padding-bottom: 20px; border-bottom: 1px solid #f2f6fc; }

.nodes-section { max-height: 500px; overflow-y: auto; }
.nodes-section h3 { font-size: 14px; font-weight: 600; color: #303133; margin-bottom: 16px; }
.nodes-list { display: flex; flex-direction: column; gap: 16px; }

.node-card { background: #fafafa; border-radius: 12px; padding: 20px; border-left: 4px solid #c0c4cc; }
.node-card.not_started { border-color: #c0c4cc; }
.node-card.in_progress { border-color: #4080ff; background: rgba(64, 128, 255, 0.05); }
.node-card.completed { border-color: #67c23a; background: rgba(103, 194, 58, 0.05); }

.node-header { display: flex; align-items: flex-start; gap: 12px; margin-bottom: 12px; }
.node-order { width: 28px; height: 28px; background: #e4e7ed; border-radius: 8px; display: flex; align-items: center; justify-content: center; font-size: 13px; font-weight: 600; color: #606266; }
.node-card.in_progress .node-order { background: #4080ff; color: #fff; }
.node-card.completed .node-order { background: #67c23a; color: #fff; }

.node-info h4 { font-size: 15px; font-weight: 600; color: #303133; margin-bottom: 6px; }
.node-meta { display: flex; gap: 8px; }
.difficulty { padding: 2px 8px; border-radius: 4px; font-size: 11px; }
.difficulty.easy { background: #ecfdf5; color: #059669; }
.difficulty.medium { background: #fef3c7; color: #d97706; }
.difficulty.hard { background: #fef2f2; color: #dc2626; }
.estimated-time { font-size: 12px; color: #909399; }

.node-status span { padding: 4px 10px; border-radius: 4px; font-size: 12px; }
.node-status .not_started { background: #f3f4f6; color: #6b7280; }
.node-status .in_progress { background: #dbeafe; color: #2563eb; }
.node-status .completed { background: #dcfce7; color: #16a34a; }

.node-description { font-size: 13px; color: #909399; margin-bottom: 12px; }

.resource-link { display: flex; align-items: center; gap: 8px; padding: 10px 14px; background: #fff; border-radius: 8px; cursor: pointer; margin-bottom: 12px; }
.resource-link svg { width: 14px; height: 14px; color: #4080ff; }
.resource-link span { font-size: 13px; color: #4080ff; }

.node-progress-bar { display: flex; align-items: center; gap: 12px; margin-bottom: 16px; }
.progress-track { flex: 1; height: 6px; background: #e4e7ed; border-radius: 3px; overflow: hidden; }
.progress-fill { height: 100%; background: linear-gradient(90deg, #4080ff, #67c23a); transition: width 0.3s; }
.node-progress-bar span { font-size: 13px; font-weight: 600; color: #4080ff; }

.node-actions { display: flex; gap: 8px; }
.action-btn { display: flex; align-items: center; gap: 6px; padding: 8px 16px; background: #fff; border: 1px solid #e4e7ed; border-radius: 6px; font-size: 13px; cursor: pointer; transition: all 0.3s; }
.action-btn:hover:not(:disabled) { background: #f5f7fa; }
.action-btn:disabled { opacity: 0.5; cursor: not-allowed; }
.action-btn.primary { background: linear-gradient(135deg, #4080ff, #67c23a); color: #fff; border: none; }
.action-btn svg { width: 14px; height: 14px; }

.recommendations-list { display: flex; flex-direction: column; gap: 16px; max-height: 600px; overflow-y: auto; }
.recommendation-card { background: #fafafa; border-radius: 12px; padding: 20px; }
.recommend-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; }
.match-score { font-size: 13px; font-weight: 600; color: #4080ff; }
.recommend-type { padding: 3px 8px; background: rgba(64, 128, 255, 0.1); color: #4080ff; border-radius: 4px; font-size: 11px; }
.recommendation-card h3 { font-size: 15px; font-weight: 600; color: #303133; margin-bottom: 8px; cursor: pointer; }
.recommendation-card h3:hover { color: #4080ff; }
.recommendation-card p { font-size: 13px; color: #909399; margin-bottom: 10px; }
.recommend-reason { padding: 10px 12px; background: #fff; border-radius: 6px; font-size: 12px; color: #606266; margin-bottom: 14px; }
.recommend-actions { display: flex; gap: 8px; }
.action-btn.secondary { background: #f5f7fa; border-color: #d9d9d9; }

.modal-overlay { position: fixed; top: 0; left: 0; right: 0; bottom: 0; background: rgba(0,0,0,0.5); display: flex; align-items: center; justify-content: center; z-index: 1000; padding: 24px; }
.modal-content { background: #fff; border-radius: 16px; width: 100%; max-width: 500px; }
.modal-content.small { max-width: 400px; }

.modal-header { display: flex; justify-content: space-between; align-items: center; padding: 20px 24px; border-bottom: 1px solid #f2f6fc; }
.modal-header h3 { font-size: 16px; font-weight: 600; color: #303133; }
.close-btn { width: 32px; height: 32px; border: none; background: #f5f7fa; border-radius: 8px; cursor: pointer; display: flex; align-items: center; justify-content: center; }
.close-btn svg { width: 16px; height: 16px; color: #909399; }

.modal-body { padding: 24px; }
.form-group { margin-bottom: 20px; }
.form-group label { display: block; font-size: 13px; font-weight: 500; color: #606266; margin-bottom: 8px; }
.form-group input, .form-group select { width: 100%; padding: 12px; border: 1px solid #e4e7ed; border-radius: 8px; font-size: 14px; outline: none; }
.form-group input:focus, .form-group select:focus { border-color: #4080ff; }

.rating-stars { display: flex; justify-content: center; gap: 8px; margin-bottom: 20px; }
.star-btn { background: none; border: none; cursor: pointer; padding: 4px; }
.star-btn svg { width: 40px; height: 40px; color: #e4e7ed; }
.star-btn.active svg { color: #f59e0b; fill: #f59e0b; }

.modal-body textarea { width: 100%; height: 80px; padding: 12px; border: 1px solid #e4e7ed; border-radius: 8px; font-size: 14px; resize: none; outline: none; }
.modal-body textarea:focus { border-color: #4080ff; }

.modal-footer { display: flex; justify-content: flex-end; gap: 12px; padding: 20px 24px; border-top: 1px solid #f2f6fc; }
.modal-btn { padding: 12px 24px; border: none; border-radius: 8px; font-size: 14px; cursor: pointer; }
.modal-btn.primary { background: linear-gradient(135deg, #4080ff, #67c23a); color: #fff; }

@media (max-width: 1200px) {
  .main-content { grid-template-columns: 1fr; }
  .progress-overview { flex-direction: column; }
  .stats-row { flex-wrap: wrap; }
  .stat-item { min-width: 140px; }
}
</style>