<template>
  <div class="agent-resources-page">
    <NavBar />
    <div class="page-container">
      <div class="status-section">
        <div class="section-header">
          <h2>智能体运行状态</h2>
          <button class="refresh-btn" @click="generateResources" :disabled="isGenerating">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M21 12a9 9 0 0 1-9 9m9-9a9 9 0 0 0-9-9m9 9H3"/>
            </svg>
            {{ isGenerating ? '生成中...' : '生成资源' }}
          </button>
        </div>
        
        <div class="agents-status">
          <div 
            v-for="agent in agentList" 
            :key="agent.agent_type"
            class="agent-card"
            :class="{ 
              active: currentAgent === agent.agent_type, 
              completed: completedAgents.includes(agent.agent_type),
              waiting: !completedAgents.includes(agent.agent_type) && currentAgent !== agent.agent_type && isGenerating
            }"
          >
            <div class="agent-icon">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path :d="agent.iconPath"/>
              </svg>
              <div v-if="currentAgent === agent.agent_type" class="pulse-ring"></div>
            </div>
            <div class="agent-info">
              <span class="agent-name">{{ agent.agent_name }}</span>
              <span class="agent-status">
                <span 
                  class="status-dot" 
                  :class="{ active: currentAgent === agent.agent_type, completed: completedAgents.includes(agent.agent_type) }"
                ></span>
                {{ getStatusText(agent.agent_type) }}
              </span>
            </div>
            <div v-if="currentAgent === agent.agent_type" class="agent-progress">
              <div class="mini-progress-bar">
                <div class="mini-progress-fill"></div>
              </div>
            </div>
          </div>
        </div>
        
        <div v-if="isGenerating" class="progress-section">
          <div class="progress-bar">
            <div class="progress-fill" :style="{ width: progress + '%' }"></div>
            <div class="progress-glow"></div>
          </div>
          <div class="progress-info">
            <span class="progress-text">{{ progressText }}</span>
            <span class="progress-percent">{{ progress }}%</span>
          </div>
          
          <div class="generation-log">
            <div 
              v-for="(log, index) in generationLogs" 
              :key="index" 
              class="log-item"
              :class="log.type"
            >
              <span class="log-icon">{{ log.icon }}</span>
              <span class="log-message">{{ log.message }}</span>
              <span class="log-time">{{ log.time }}</span>
            </div>
          </div>
        </div>
        
        <div v-else class="status-summary">
          <div class="summary-item">
            <span class="summary-value">{{ completedAgents.length }}</span>
            <span class="summary-label">智能体已完成</span>
          </div>
          <div class="summary-item">
            <span class="summary-value">{{ resources.length }}</span>
            <span class="summary-label">学习资源</span>
          </div>
          <div class="summary-item">
            <span class="summary-value">{{ favorites.length }}</span>
            <span class="summary-label">已收藏</span>
          </div>
        </div>
      </div>
      
      <div class="resources-section">
        <div class="section-header">
          <h2>学习资源库</h2>
          <div class="filter-tabs">
            <button 
              v-for="tab in resourceTabs" 
              :key="tab.type"
              class="filter-tab"
              :class="{ active: activeTab === tab.type }"
              @click="activeTab = tab.type"
            >
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path :d="tab.iconPath"/>
              </svg>
              {{ tab.label }}
              <span class="tab-count">{{ getResourceCount(tab.type) }}</span>
            </button>
          </div>
        </div>
        
        <div class="resources-grid">
          <div 
            v-for="resource in filteredResources" 
            :key="resource.id"
            class="resource-card"
            @click="showResourceDetail(resource)"
          >
            <div class="resource-badge" :class="getResourceIconClass(resource.type)">
              {{ getResourceTypeLabel(resource.type).slice(0, 2) }}
            </div>
            <div class="resource-content">
              <h3 class="resource-title">{{ resource.title }}</h3>
              <p class="resource-desc">{{ resource.description?.slice(0, 100) }}...</p>
              <div class="resource-meta">
                <span class="resource-type">{{ getResourceTypeLabel(resource.type) }}</span>
                <span class="resource-difficulty" :class="resource.difficulty">{{ resource.difficulty }}</span>
              </div>
              <div class="resource-tags">
                <span v-for="tag in (resource.tags?.slice(0, 3) || [])" :key="tag" class="tag">{{ tag }}</span>
              </div>
            </div>
            <div class="resource-actions">
              <button 
                class="favorite-btn"
                :class="{ favorited: isFavorited(resource.id) }"
                @click.stop="toggleFavorite(resource.id)"
                :title="isFavorited(resource.id) ? '取消收藏' : '收藏'"
              >
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"/>
                </svg>
              </button>
              <button class="view-btn" @click.stop="showResourceDetail(resource)" title="查看详情">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"/>
                  <path d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z"/>
                </svg>
              </button>
            </div>
          </div>
        </div>
        
        <div v-if="filteredResources.length === 0" class="empty-state">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253"/>
          </svg>
          <p>暂无{{ getActiveTabLabel() }}资源</p>
          <button class="empty-action" @click="generateResources">立即生成</button>
        </div>
      </div>
    </div>
    
    <div v-if="showDetail" class="modal-overlay" @click="closeDetail">
      <div class="modal-content" @click.stop>
        <div class="modal-header">
          <div class="header-left">
            <span class="resource-badge" :class="getResourceIconClass(selectedResource?.type)">
              {{ getResourceTypeLabel(selectedResource?.type).slice(0, 2) }}
            </span>
            <h3>{{ selectedResource?.title }}</h3>
          </div>
          <div class="header-actions">
            <button 
              class="favorite-btn"
              :class="{ favorited: isFavorited(selectedResource?.id) }"
              @click="toggleFavorite(selectedResource?.id)"
            >
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"/>
              </svg>
            </button>
            <button class="close-btn" @click="closeDetail">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M18 6L6 18M6 6l12 12"/>
              </svg>
            </button>
          </div>
        </div>
        
        <div class="modal-body">
          <div v-if="isDocumentType" class="document-content">
            <MarkdownViewer :content="selectedResource.description" />
          </div>
          
          <div v-else-if="selectedResource?.type === 'code'" class="code-content">
            <div class="code-header">
              <span class="code-lang">Python</span>
              <button class="copy-btn" @click="copyCode">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M16 1H4a2 2 0 0 0-2 2v14h2l3-3h6l3 3h2v-14a2 2 0 0 0-2-2z"/>
                </svg>
                {{ copied ? '已复制' : '复制' }}
              </button>
            </div>
            <pre class="code-block"><code>{{ selectedResource.description }}</code></pre>
          </div>
          
          <div v-else-if="selectedResource?.type === 'mindmap'" class="mindmap-content">
            <div class="mindmap-tree">
              <div v-for="(item, index) in parsedMindmap" :key="index" class="mindmap-node">
                <div class="node-title">{{ item.title }}</div>
                <div v-if="item.children" class="node-children">
                  <div v-for="(child, cIndex) in item.children" :key="cIndex" class="mindmap-child">
                    {{ child }}
                  </div>
                </div>
              </div>
            </div>
          </div>
          
          <div v-else-if="selectedResource?.type === 'exercise'" class="exercise-content">
            <div v-for="(q, i) in parsedQuestions" :key="i" class="question">
              <div class="question-header">
                <span class="q-number">第 {{ i + 1 }} 题</span>
                <span class="q-type">{{ q.type }}</span>
              </div>
              <p class="q-text">{{ q.question }}</p>
              <div v-if="q.options" class="options">
                <span 
                  v-for="(opt, j) in q.options" 
                  :key="j" 
                  class="option"
                  :class="{ correct: j.toString() === q.answer }"
                >
                  {{ opt }}
                </span>
              </div>
              <div class="answer-section">
                <span class="answer-label">答案：</span>
                <span class="answer-value">{{ q.answer }}</span>
                <span v-if="q.explanation" class="explanation">
                  <br/>解析：{{ q.explanation }}
                </span>
              </div>
            </div>
          </div>
          
          <div v-else class="default-content">
            <p>{{ selectedResource?.description }}</p>
          </div>
        </div>
        
        <div class="modal-footer">
          <button class="modal-btn secondary">下载资源</button>
          <button class="modal-btn primary">开始学习</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import NavBar from '../components/NavBar.vue'
import MarkdownViewer from '../components/MarkdownViewer.vue'
import { request } from '../utils/axios'

const agentList = ref([
  { agent_type: 'profile_analysis', agent_name: '画像分析', iconPath: 'M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z' },
  { agent_type: 'path_planning', agent_name: '路径规划', iconPath: 'M13 10V3L4 14h7v7l9-11h-7z' },
  { agent_type: 'document_generation', agent_name: '文档生成', iconPath: 'M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8l-6-6z' },
  { agent_type: 'practice_generation', agent_name: '练习生成', iconPath: 'M9 7h6m0 10v-3m-3 3h.01M9 17h.01M9 14h.01M12 14h.01M15 11h.01M12 11h.01M9 11h.01M7 21h10a2 2 0 0 0 2-2V5a2 2 0 0 0-2-2H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2z' },
  { agent_type: 'audit_validation', agent_name: '审核校验', iconPath: 'M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z' }
])

const resourceTabs = ref([
  { type: 'all', label: '全部', iconPath: 'M13 10V3L4 14h7v7l9-11h-7z' },
  { type: 'document', label: '文档', iconPath: 'M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8l-6-6z' },
  { type: 'mindmap', label: '思维导图', iconPath: 'M9 16.17L4.83 12l-1.42 1.41L9 19 21 7l-1.41-1.41z' },
  { type: 'exercise', label: '练习题', iconPath: 'M9 7h6m0 10v-3m-3 3h.01M9 17h.01M9 14h.01M12 14h.01M15 11h.01M12 11h.01M9 11h.01M7 21h10a2 2 0 0 0 2-2V5a2 2 0 0 0-2-2H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2z' },
  { type: 'code', label: '代码案例', iconPath: 'M10 20l4-16m4 4l4 4-4 4M6 16l-4-4 4-4' },
  { type: 'resource', label: '拓展阅读', iconPath: 'M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253' }
])

const resources = ref([])
const favorites = ref([])
const showDetail = ref(false)
const selectedResource = ref(null)
const isGenerating = ref(false)
const currentAgent = ref('')
const completedAgents = ref([])
const progress = ref(0)
const progressText = ref('准备开始...')
const activeTab = ref('all')
const generationLogs = ref([])
const copied = ref(false)

const filteredResources = computed(() => {
  return activeTab.value === 'all' ? resources.value : resources.value.filter(r => r.type === activeTab.value)
})

const isDocumentType = computed(() => {
  return ['document', 'resource'].includes(selectedResource.value?.type)
})

const parsedQuestions = computed(() => {
  if (!selectedResource.value?.description) return []
  try {
    const data = JSON.parse(selectedResource.value.description)
    return data.questions || data || []
  } catch {
    return [{ question: selectedResource.value.description, type: '问答题', answer: '暂无答案' }]
  }
})

const parsedMindmap = computed(() => {
  if (!selectedResource.value?.description) return []
  try {
    const data = JSON.parse(selectedResource.value.description)
    return data.structure || data.nodes || [{ title: selectedResource.value.title, children: ['加载中...'] }]
  } catch {
    return [{ title: selectedResource.value?.title || '思维导图', children: ['暂无数据'] }]
  }
})

const getResourceCount = (type) => {
  return type === 'all' ? resources.value.length : resources.value.filter(r => r.type === type).length
}

const getResourceIconClass = (type) => {
  const classes = { 
    document: 'blue', 
    mindmap: 'green', 
    exercise: 'orange', 
    code: 'purple',
    resource: 'cyan'
  }
  return classes[type] || 'gray'
}

const getResourceTypeLabel = (type) => {
  const labels = { 
    document: '课程文档', 
    mindmap: '思维导图', 
    exercise: '练习题', 
    code: '代码案例',
    resource: '拓展阅读'
  }
  return labels[type] || '其他'
}

const getStatusText = (agentType) => {
  if (currentAgent.value === agentType) return '运行中'
  if (completedAgents.value.includes(agentType)) return '已完成'
  return isGenerating.value ? '等待中' : '空闲'
}

const getActiveTabLabel = () => {
  return resourceTabs.value.find(t => t.type === activeTab.value)?.label || ''
}

const isFavorited = (id) => favorites.value.includes(id)

const toggleFavorite = (id) => {
  if (!id) return
  const idx = favorites.value.indexOf(id)
  if (idx > -1) favorites.value.splice(idx, 1)
  else favorites.value.push(id)
  localStorage.setItem('favorites', JSON.stringify(favorites.value))
}

const showResourceDetail = (resource) => {
  selectedResource.value = resource
  showDetail.value = true
}

const closeDetail = () => {
  showDetail.value = false
  selectedResource.value = null
}

const copyCode = () => {
  if (selectedResource.value?.description) {
    navigator.clipboard.writeText(selectedResource.value.description)
    copied.value = true
    setTimeout(() => copied.value = false, 2000)
  }
}

const addLog = (message, type = 'info') => {
  const icons = { info: 'ℹ️', success: '✅', warning: '⚠️', error: '❌' }
  const now = new Date()
  const timeStr = `${now.getHours().toString().padStart(2, '0')}:${now.getMinutes().toString().padStart(2, '0')}:${now.getSeconds().toString().padStart(2, '0')}`
  generationLogs.value.push({ message, type, icon: icons[type], time: timeStr })
}

const generateResources = async () => {
  isGenerating.value = true
  progress.value = 0
  completedAgents.value = []
  generationLogs.value = []
  
  addLog('开始生成个性化学习资源...', 'info')
  
  const order = ['profile_analysis', 'path_planning', 'document_generation', 'practice_generation', 'audit_validation']
  
  for (let i = 0; i < order.length; i++) {
    currentAgent.value = order[i]
    const agentName = agentList.value.find(a => a.agent_type === order[i])?.agent_name
    progressText.value = `${agentName} 工作中...`
    addLog(`${agentName} 开始处理...`, 'info')
    
    await new Promise(r => setTimeout(r, 600 + Math.random() * 400))
    
    progress.value = ((i + 1) / order.length) * 100
    completedAgents.value.push(order[i])
    addLog(`${agentName} 完成`, 'success')
  }
  
  progressText.value = '正在保存资源...'
  addLog('正在保存生成的资源到数据库...', 'info')
  
  try {
    const res = await request.post('/api/agent/generate/resources', { student_id: 1, topics: ['机器学习', '深度学习'] })
    if (res.code === 200) {
      await loadResources()
      addLog('资源生成成功！', 'success')
    } else {
      addLog('资源保存失败', 'error')
    }
  } catch (e) { 
    console.error(e)
    addLog('生成过程中出现错误', 'error')
  } finally {
    isGenerating.value = false
    currentAgent.value = ''
    progressText.value = '生成完成'
  }
}

const loadResources = async () => {
  try {
    const res = await request.get('/api/agent/resources/1')
    if (res.code === 200) {
      resources.value = res.data.resources || []
    }
  } catch (e) { 
    console.error(e) 
  }
}

onMounted(() => {
  const saved = localStorage.getItem('favorites')
  if (saved) favorites.value = JSON.parse(saved)
  loadResources()
})
</script>

<style scoped>
.agent-resources-page { min-height: 100vh; background: linear-gradient(135deg, #f5f7fa 0%, #e4e8f0 100%); }
.page-container { padding-top: 80px; max-width: 1400px; margin: 0 auto; padding-left: 24px; padding-right: 24px; padding-bottom: 40px; }

.section-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
.section-header h2 { font-size: 18px; font-weight: 600; color: #303133; display: flex; align-items: center; gap: 8px; }

.refresh-btn { display: flex; align-items: center; gap: 8px; padding: 10px 20px; background: linear-gradient(135deg, #4080ff, #67c23a); color: #fff; border: none; border-radius: 8px; cursor: pointer; font-size: 14px; transition: all 0.3s; box-shadow: 0 4px 12px rgba(64, 128, 255, 0.3); }
.refresh-btn:hover:not(:disabled) { transform: translateY(-2px); box-shadow: 0 6px 16px rgba(64, 128, 255, 0.4); }
.refresh-btn svg { width: 16px; height: 16px; }
.refresh-btn:disabled { opacity: 0.6; cursor: not-allowed; }

.status-section { background: #fff; border-radius: 16px; padding: 24px; margin-bottom: 24px; box-shadow: 0 4px 16px rgba(0,0,0,0.06); }

.agents-status { display: grid; grid-template-columns: repeat(5, 1fr); gap: 16px; margin-bottom: 24px; }
.agent-card { display: flex; flex-direction: column; align-items: center; padding: 20px; background: #fafafa; border-radius: 12px; border: 2px solid transparent; transition: all 0.3s; position: relative; }
.agent-card.active { background: linear-gradient(135deg, rgba(64,128,255,0.1), rgba(64,128,255,0.05)); border-color: #4080ff; }
.agent-card.completed { background: linear-gradient(135deg, rgba(103,194,58,0.1), rgba(103,194,58,0.05)); border-color: #67c23a; }
.agent-card.waiting { opacity: 0.6; }

.agent-icon { width: 56px; height: 56px; background: #e8f0fe; border-radius: 14px; display: flex; align-items: center; justify-content: center; margin-bottom: 12px; position: relative; }
.agent-icon svg { width: 26px; height: 26px; color: #4080ff; }
.agent-card.completed .agent-icon { background: #e8f5e9; }
.agent-card.completed .agent-icon svg { color: #67c23a; }

.pulse-ring { position: absolute; top: -4px; left: -4px; right: -4px; bottom: -4px; border: 2px solid #4080ff; border-radius: 16px; animation: pulse-ring 1.5s infinite; }
@keyframes pulse-ring { 0% { transform: scale(1); opacity: 1; } 100% { transform: scale(1.15); opacity: 0; } }

.agent-name { font-size: 13px; font-weight: 600; color: #303133; margin-bottom: 6px; text-align: center; }
.agent-status { display: flex; align-items: center; gap: 6px; font-size: 12px; color: #909399; }

.status-dot { width: 8px; height: 8px; border-radius: 50%; background: #c0c4cc; transition: all 0.3s; }
.status-dot.active { background: #4080ff; animation: pulse 1.5s infinite; }
.status-dot.completed { background: #67c23a; }
@keyframes pulse { 0%,100% { opacity: 1; transform: scale(1); } 50% { opacity: 0.5; transform: scale(1.2); } }

.agent-progress { width: 100%; margin-top: 8px; }
.mini-progress-bar { height: 3px; background: #e4e7ed; border-radius: 2px; overflow: hidden; }
.mini-progress-fill { height: 100%; background: linear-gradient(90deg, #4080ff, #67c23a); animation: mini-progress 0.5s infinite; }
@keyframes mini-progress { 0% { width: 0%; } 100% { width: 100%; } }

.progress-section { margin-top: 20px; }
.progress-bar { height: 10px; background: #e4e7ed; border-radius: 6px; overflow: hidden; position: relative; margin-bottom: 12px; }
.progress-fill { height: 100%; background: linear-gradient(90deg, #4080ff, #67c23a); transition: width 0.3s; border-radius: 6px; }
.progress-glow { position: absolute; top: 0; left: 0; right: 0; bottom: 0; background: linear-gradient(90deg, rgba(64,128,255,0.3), rgba(103,194,58,0.3)); animation: glow 2s infinite; }
@keyframes glow { 0%,100% { opacity: 0.5; } 50% { opacity: 1; } }

.progress-info { display: flex; justify-content: space-between; align-items: center; }
.progress-text { font-size: 14px; color: #606266; }
.progress-percent { font-size: 14px; font-weight: 600; color: #4080ff; }

.generation-log { margin-top: 16px; background: #f8f9fa; border-radius: 8px; padding: 12px; max-height: 150px; overflow-y: auto; }
.log-item { display: flex; align-items: center; gap: 8px; padding: 6px 0; font-size: 13px; color: #606266; }
.log-item.success { color: #67c23a; }
.log-item.warning { color: #e6a23c; }
.log-item.error { color: #f56c6c; }
.log-icon { font-size: 14px; }
.log-time { margin-left: auto; font-size: 11px; color: #c0c4cc; }

.status-summary { display: flex; gap: 32px; margin-top: 20px; padding-top: 20px; border-top: 1px dashed #e4e7ed; }
.summary-item { text-align: center; }
.summary-value { display: block; font-size: 28px; font-weight: 700; color: #4080ff; }
.summary-label { font-size: 13px; color: #909399; }

.resources-section { background: #fff; border-radius: 16px; padding: 24px; box-shadow: 0 4px 16px rgba(0,0,0,0.06); }

.filter-tabs { display: flex; gap: 8px; }
.filter-tab { display: flex; align-items: center; gap: 6px; padding: 8px 16px; background: #f5f7fa; border: none; border-radius: 8px; font-size: 13px; color: #606266; cursor: pointer; transition: all 0.3s; }
.filter-tab:hover { background: #e8f0fe; color: #4080ff; }
.filter-tab.active { background: linear-gradient(135deg, #4080ff, #67c23a); color: #fff; }
.filter-tab svg { width: 14px; height: 14px; }
.tab-count { background: rgba(0,0,0,0.1); padding: 2px 8px; border-radius: 10px; font-size: 11px; margin-left: 4px; }
.filter-tab.active .tab-count { background: rgba(255,255,255,0.3); }

.resources-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 20px; margin-top: 24px; }
.resource-card { background: #fff; border-radius: 14px; padding: 20px; cursor: pointer; display: flex; flex-direction: column; gap: 12px; transition: all 0.3s; border: 1px solid #e4e7ed; position: relative; }
.resource-card:hover { transform: translateY(-4px); box-shadow: 0 8px 24px rgba(0,0,0,0.1); border-color: #4080ff; }

.resource-badge { width: 36px; height: 36px; border-radius: 10px; display: flex; align-items: center; justify-content: center; font-size: 14px; font-weight: 600; color: #fff; position: absolute; top: 20px; right: 20px; }
.resource-badge.blue { background: linear-gradient(135deg, #667eea, #764ba2); }
.resource-badge.green { background: linear-gradient(135deg, #11998e, #38ef7d); }
.resource-badge.orange { background: linear-gradient(135deg, #fc4a1a, #f7b733); }
.resource-badge.purple { background: linear-gradient(135deg, #a8edea, #fed6e3); color: #606266; }
.resource-badge.cyan { background: linear-gradient(135deg, #2193b0, #6dd5ed); }
.resource-badge.gray { background: linear-gradient(135deg, #434343, #000); }

.resource-title { font-size: 16px; font-weight: 600; color: #303133; margin-top: 8px; }
.resource-desc { font-size: 13px; color: #909399; line-height: 1.5; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }

.resource-meta { display: flex; gap: 8px; }
.resource-type, .resource-difficulty { padding: 4px 10px; border-radius: 4px; font-size: 12px; background: #e8f0fe; color: #4080ff; }
.resource-difficulty { background: #fef3c7; color: #d97706; }
.resource-difficulty.hard { background: #fef2f2; color: #dc2626; }
.resource-difficulty.easy { background: #ecfdf5; color: #059669; }

.resource-tags { display: flex; flex-wrap: wrap; gap: 6px; }
.tag { padding: 3px 8px; background: rgba(64, 128, 255, 0.08); color: #4080ff; border-radius: 4px; font-size: 11px; }

.resource-actions { display: flex; gap: 8px; margin-top: auto; }
.favorite-btn, .view-btn { width: 36px; height: 36px; border: none; border-radius: 8px; background: #f5f7fa; cursor: pointer; display: flex; align-items: center; justify-content: center; transition: all 0.3s; }
.favorite-btn svg, .view-btn svg { width: 16px; height: 16px; color: #909399; }
.favorite-btn:hover svg, .view-btn:hover svg { color: #4080ff; }
.favorite-btn.favorited svg { color: #f56c6c; fill: #f56c6c; }

.empty-state { display: flex; flex-direction: column; align-items: center; padding: 80px 40px; color: #c0c4cc; }
.empty-state svg { width: 72px; height: 72px; margin-bottom: 16px; }
.empty-state p { font-size: 15px; margin-bottom: 20px; }
.empty-action { padding: 12px 32px; background: linear-gradient(135deg, #4080ff, #67c23a); color: #fff; border: none; border-radius: 8px; font-size: 14px; cursor: pointer; }

.modal-overlay { position: fixed; top: 0; left: 0; right: 0; bottom: 0; background: rgba(0,0,0,0.5); display: flex; align-items: center; justify-content: center; z-index: 1000; padding: 24px; animation: fadeIn 0.2s; }
@keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }

.modal-content { background: #fff; border-radius: 16px; width: 100%; max-width: 900px; max-height: 85vh; display: flex; flex-direction: column; animation: slideUp 0.3s; }
@keyframes slideUp { from { transform: translateY(20px); opacity: 0; } to { transform: translateY(0); opacity: 1; } }

.modal-header { display: flex; justify-content: space-between; align-items: center; padding: 20px 24px; border-bottom: 1px solid #f2f6fc; }
.header-left { display: flex; align-items: center; gap: 12px; }
.header-left h3 { font-size: 18px; font-weight: 600; color: #303133; }
.header-actions { display: flex; gap: 8px; }
.header-actions .favorite-btn { width: 40px; height: 40px; }
.close-btn { width: 40px; height: 40px; border: none; background: #f5f7fa; border-radius: 8px; cursor: pointer; display: flex; align-items: center; justify-content: center; }
.close-btn svg { width: 18px; height: 18px; color: #909399; }

.modal-body { flex: 1; overflow-y: auto; padding: 24px; font-size: 14px; line-height: 1.8; }

.document-content { color: #303133; }

.code-content { background: #1e1e1e; border-radius: 10px; overflow: hidden; margin-bottom: 16px; }
.code-header { display: flex; justify-content: space-between; align-items: center; padding: 12px 16px; background: #2d2d2d; }
.code-lang { color: #e4e4e4; font-size: 13px; font-weight: 600; }
.copy-btn { display: flex; align-items: center; gap: 6px; padding: 6px 12px; background: #3d3d3d; color: #e4e4e4; border: none; border-radius: 4px; cursor: pointer; font-size: 12px; }
.copy-btn:hover { background: #4d4d4d; }
.copy-btn svg { width: 14px; height: 14px; }
.code-block { background: #1e1e1e; color: #d4d4d4; padding: 20px; overflow-x: auto; font-family: 'Monaco', 'Menlo', 'Consolas', monospace; font-size: 13px; line-height: 1.6; border: none; margin: 0; }

.mindmap-content { padding: 20px; background: #fafafa; border-radius: 10px; }
.mindmap-tree { display: flex; flex-direction: column; gap: 16px; }
.mindmap-node { padding: 16px; background: #fff; border-radius: 10px; border-left: 4px solid #4080ff; }
.node-title { font-size: 15px; font-weight: 600; color: #303133; margin-bottom: 12px; }
.node-children { display: grid; grid-template-columns: repeat(2, 1fr); gap: 8px; }
.mindmap-child { padding: 8px 12px; background: #f0f5ff; border-radius: 6px; font-size: 13px; color: #4080ff; }

.exercise-content { display: flex; flex-direction: column; gap: 20px; }
.question { padding: 20px; background: #fafafa; border-radius: 12px; }
.question-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; }
.q-number { font-size: 13px; font-weight: 600; color: #4080ff; }
.q-type { padding: 4px 10px; background: #e8f0fe; color: #4080ff; border-radius: 4px; font-size: 12px; }
.q-text { font-size: 14px; color: #303133; line-height: 1.6; margin-bottom: 16px; }
.options { display: flex; flex-direction: column; gap: 10px; }
.option { padding: 12px 16px; background: #fff; border-radius: 8px; font-size: 14px; color: #606266; border: 2px solid transparent; }
.option.correct { background: #ecfdf5; border-color: #10b981; color: #059669; }
.answer-section { margin-top: 16px; padding-top: 16px; border-top: 1px dashed #e4e7ed; }
.answer-label { font-weight: 600; color: #606266; }
.answer-value { color: #67c23a; font-weight: 600; }
.explanation { color: #909399; font-size: 13px; }

.modal-footer { display: flex; justify-content: flex-end; gap: 12px; padding: 20px 24px; border-top: 1px solid #f2f6fc; }
.modal-btn { padding: 12px 28px; border: none; border-radius: 8px; font-size: 14px; cursor: pointer; transition: all 0.3s; }
.modal-btn.secondary { background: #f5f7fa; color: #606266; }
.modal-btn.secondary:hover { background: #e4e7ed; }
.modal-btn.primary { background: linear-gradient(135deg, #4080ff, #67c23a); color: #fff; box-shadow: 0 4px 12px rgba(64, 128, 255, 0.3); }
.modal-btn.primary:hover { transform: translateY(-2px); box-shadow: 0 6px 16px rgba(64, 128, 255, 0.4); }

@media (max-width: 1200px) {
  .agents-status { grid-template-columns: repeat(2, 1fr); }
  .resources-grid { grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); }
}

@media (max-width: 768px) {
  .agents-status { grid-template-columns: 1fr; }
  .status-summary { flex-direction: column; gap: 16px; }
  .filter-tabs { flex-wrap: wrap; }
}
</style>