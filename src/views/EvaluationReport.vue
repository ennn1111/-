<template>
  <div class="evaluation-page">
    <NavBar />
    <div class="page-container">
      <!-- 页面头部 -->
      <div class="page-header">
        <div class="header-content">
          <h1>学习效果评估报告</h1>
          <p>基于您的学习数据生成多维度评估报告</p>
        </div>
        <div class="header-actions">
          <select v-model="reportType" @change="loadReport">
            <option value="summary">实时评估摘要</option>
            <option value="weekly">本周报告</option>
            <option value="monthly">本月报告</option>
          </select>
          <button class="refresh-btn" @click="refreshData">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M21 12a9 9 0 0 1-9 9m9-9a9 9 0 0 0-9-9m9 9H3"/>
            </svg>
            刷新数据
          </button>
        </div>
      </div>

      <!-- 综合评分卡片 -->
      <div class="score-card">
        <div class="score-ring">
          <svg viewBox="0 0 120 120">
            <circle cx="60" cy="60" r="50" fill="none" stroke="#e4e7ed" stroke-width="8"/>
            <circle cx="60" cy="60" r="50" fill="none" stroke="url(#scoreGradient)" stroke-width="8" stroke-linecap="round"
              :stroke-dasharray="circumference" :stroke-dashoffset="scoreOffset"/>
            <defs>
              <linearGradient id="scoreGradient" x1="0%" y1="0%" x2="100%" y2="0%">
                <stop offset="0%" :stop-color="getScoreColor().start"/>
                <stop offset="100%" :stop-color="getScoreColor().end"/>
              </linearGradient>
            </defs>
          </svg>
          <div class="score-content">
            <span class="score-value">{{ evaluationData.overall_score }}</span>
            <span class="score-label">综合评分</span>
          </div>
        </div>
        <div class="score-info">
          <div class="info-item">
            <span class="info-icon blue">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"/>
              </svg>
            </span>
            <div class="info-content">
              <span class="info-value">{{ evaluationData.accuracy_rate }}%</span>
              <span class="info-label">答题正确率</span>
            </div>
          </div>
          <div class="info-item">
            <span class="info-icon green">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M12 8v4l3 3"/>
                <circle cx="12" cy="12" r="10"/>
              </svg>
            </span>
            <div class="info-content">
              <span class="info-value">{{ formatTime(evaluationData.average_time_spent) }}</span>
              <span class="info-label">平均答题时长</span>
            </div>
          </div>
          <div class="info-item">
            <span class="info-icon orange">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6"/>
              </svg>
            </span>
            <div class="info-content">
              <span class="info-value">{{ evaluationData.resource_completion_rate }}%</span>
              <span class="info-label">资源完成率</span>
            </div>
          </div>
        </div>
      </div>

      <div class="stats-row">
        <!-- 知识点掌握度 -->
        <div class="stats-card">
          <div class="card-header">
            <h2>知识点掌握度</h2>
          </div>
          <div class="mastery-list">
            <div v-for="(level, point) in evaluationData.knowledge_mastery" :key="point" class="mastery-item">
              <div class="mastery-header">
                <span class="mastery-name">{{ point }}</span>
                <span class="mastery-percent">{{ level.toFixed(1) }}%</span>
              </div>
              <div class="mastery-bar">
                <div 
                  class="mastery-fill" 
                  :style="{ width: level + '%', background: getMasteryColor(level) }"
                ></div>
              </div>
            </div>
            <div v-if="Object.keys(evaluationData.knowledge_mastery).length === 0" class="empty-mastery">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253"/>
              </svg>
              <p>暂无知识点数据</p>
            </div>
          </div>
        </div>

        <!-- 学习效率 -->
        <div class="stats-card">
          <div class="card-header">
            <h2>学习效率分析</h2>
          </div>
          <div class="efficiency-chart">
            <div class="efficiency-item">
              <div class="efficiency-ring">
                <svg viewBox="0 0 80 80">
                  <circle cx="40" cy="40" r="32" fill="none" stroke="#e4e7ed" stroke-width="6"/>
                  <circle cx="40" cy="40" r="32" fill="none" stroke="#4080ff" stroke-width="6" stroke-linecap="round"
                    :stroke-dasharray="efficiencyCircumference" :stroke-dashoffset="efficiencyOffset"/>
                </svg>
                <span class="efficiency-value">{{ evaluationData.learning_efficiency }}</span>
              </div>
              <span class="efficiency-label">学习效率</span>
            </div>
            <div class="efficiency-details">
              <div class="detail-row">
                <span class="detail-label">时间效率</span>
                <div class="detail-bar">
                  <div class="detail-fill" :style="{ width: Math.min(100, evaluationData.learning_efficiency) + '%' }"></div>
                </div>
              </div>
              <div class="detail-row">
                <span class="detail-label">学习质量</span>
                <div class="detail-bar">
                  <div class="detail-fill quality" :style="{ width: Math.min(100, evaluationData.overall_score) + '%' }"></div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div class="stats-row">
        <!-- 学习趋势 -->
        <div class="stats-card">
          <div class="card-header">
            <h2>学习趋势</h2>
            <span class="trend-indicator" :class="evaluationData.recent_improvement >= 0 ? 'positive' : 'negative'">
              {{ evaluationData.recent_improvement >= 0 ? '+' : '' }}{{ evaluationData.recent_improvement }}%
            </span>
          </div>
          <div class="trend-chart">
            <div class="chart-container">
              <div class="chart-bars">
                <div 
                  v-for="(value, index) in trendData" 
                  :key="index"
                  class="bar-wrapper"
                >
                  <div 
                    class="bar" 
                    :style="{ height: value + '%' }"
                    :class="{ highlight: index === trendData.length - 1 }"
                  ></div>
                  <span class="bar-label">{{ ['周一', '周二', '周三', '周四', '周五', '周六', '周日'][index] }}</span>
                </div>
              </div>
              <div class="chart-grid">
                <span>100%</span>
                <span>75%</span>
                <span>50%</span>
                <span>25%</span>
                <span>0%</span>
              </div>
            </div>
            <div class="trend-summary">
              <div class="summary-item">
                <span class="summary-label">本周进步</span>
                <span class="summary-value" :class="evaluationData.recent_improvement >= 0 ? 'positive' : 'negative'">
                  {{ evaluationData.recent_improvement >= 0 ? '+' : '' }}{{ evaluationData.recent_improvement }}%
                </span>
              </div>
            </div>
          </div>
        </div>

        <!-- 擅长与薄弱领域 -->
        <div class="stats-card">
          <div class="card-header">
            <h2>能力分析</h2>
          </div>
          <div class="ability-analysis">
            <div class="ability-section">
              <div class="section-header strengths">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"/>
                </svg>
                <span>擅长领域</span>
              </div>
              <div class="ability-list">
                <span 
                  v-for="area in evaluationData.strength_areas" 
                  :key="area" 
                  class="ability-tag strengths"
                >
                  {{ area }}
                </span>
                <span v-if="evaluationData.strength_areas.length === 0" class="empty-tag">暂无数据</span>
              </div>
            </div>
            <div class="ability-section">
              <div class="section-header weaknesses">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M6 18L18 6M6 6l12 12"/>
                </svg>
                <span>薄弱领域</span>
              </div>
              <div class="ability-list">
                <span 
                  v-for="area in evaluationData.weakness_areas" 
                  :key="area" 
                  class="ability-tag weaknesses"
                >
                  {{ area }}
                </span>
                <span v-if="evaluationData.weakness_areas.length === 0" class="empty-tag">暂无数据</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 学习建议 -->
      <div class="suggestions-card">
        <div class="card-header">
          <h2>学习建议</h2>
          <button class="action-btn" @click="goToLearningCenter">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M13 10V3L4 14h7v7l9-11h-7z"/>
            </svg>
            开始学习
          </button>
        </div>
        <div class="suggestions-list">
          <div 
            v-for="(suggestion, index) in evaluationData.suggestions" 
            :key="index"
            class="suggestion-item"
          >
            <div class="suggestion-icon">
              <span>{{ index + 1 }}</span>
            </div>
            <div class="suggestion-content">
              <p>{{ suggestion }}</p>
            </div>
          </div>
        </div>
      </div>

      <!-- 评估报告列表 -->
      <div class="reports-section">
        <div class="card-header">
          <h2>历史评估报告</h2>
        </div>
        <div class="reports-grid">
          <div 
            v-for="report in reports" 
            :key="report.id"
            class="report-card"
          >
            <div class="report-header">
              <div class="report-type">{{ getReportTypeLabel(report.report_type) }}</div>
              <div class="report-date">{{ formatDate(report.created_at) }}</div>
            </div>
            <div class="report-score">
              <span class="score">{{ report.overall_score }}</span>
              <span class="score-label">综合评分</span>
            </div>
            <div class="report-summary">{{ report.summary }}</div>
            <button class="view-report-btn">查看详情</button>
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

const studentId = ref(1)
const reportType = ref('summary')
const loading = ref(false)

const evaluationData = ref({
  accuracy_rate: 0,
  average_time_spent: 0,
  knowledge_mastery: {},
  resource_completion_rate: 0,
  learning_efficiency: 0,
  overall_score: 0,
  strength_areas: [],
  weakness_areas: [],
  recent_improvement: 0,
  suggestions: []
})

const reports = ref([])

// 模拟趋势数据
const trendData = ref([65, 72, 58, 80, 75, 88, 70])

const circumference = 2 * Math.PI * 50
const efficiencyCircumference = 2 * Math.PI * 32

const scoreOffset = computed(() => {
  return circumference - (evaluationData.value.overall_score / 100) * circumference
})

const efficiencyOffset = computed(() => {
  return efficiencyCircumference - (evaluationData.value.learning_efficiency / 100) * efficiencyCircumference
})

const formatTime = (seconds) => {
  if (!seconds) return '0秒'
  const mins = Math.floor(seconds / 60)
  const secs = seconds % 60
  if (mins > 0) {
    return `${mins}分${secs > 0 ? secs + '秒' : ''}`
  }
  return `${secs}秒`
}

const formatDate = (timestamp) => {
  if (!timestamp) return ''
  const date = new Date(timestamp)
  return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')}`
}

const getScoreColor = () => {
  const score = evaluationData.value.overall_score
  if (score >= 80) return { start: '#67c23a', end: '#85ce61' }
  if (score >= 60) return { start: '#e6a23c', end: '#f0c78a' }
  return { start: '#f56c6c', end: '#f89898' }
}

const getMasteryColor = (level) => {
  if (level >= 80) return 'linear-gradient(90deg, #67c23a, #85ce61)'
  if (level >= 50) return 'linear-gradient(90deg, #e6a23c, #f0c78a)'
  return 'linear-gradient(90deg, #f56c6c, #f89898)'
}

const getReportTypeLabel = (type) => {
  const labels = { weekly: '周报', monthly: '月报', topic: '专题报告', overall: '综合报告' }
  return labels[type] || type
}

const loadReport = async () => {
  loading.value = true
  try {
    if (reportType.value === 'summary') {
      const res = await request.get(`/api/evaluation/summary/${studentId.value}`)
      if (res.code === 200) {
        evaluationData.value = res.data
      }
    } else {
      const res = await request.post(`/api/evaluation/report?student_id=${studentId.value}`, {
        report_type: reportType.value
      })
      if (res.code === 200) {
        await loadSummary()
      }
    }
    await loadReports()
  } catch (error) {
    console.error('加载报告失败:', error)
  } finally {
    loading.value = false
  }
}

const loadSummary = async () => {
  try {
    const res = await request.get(`/api/evaluation/summary/${studentId.value}`)
    if (res.code === 200) {
      evaluationData.value = res.data
    }
  } catch (error) {
    console.error('加载摘要失败:', error)
  }
}

const loadReports = async () => {
  try {
    const res = await request.get(`/api/evaluation/report/${studentId.value}`)
    if (res.code === 200) {
      reports.value = res.data.reports || []
    }
  } catch (error) {
    console.error('加载报告列表失败:', error)
  }
}

const refreshData = () => {
  loadReport()
}

const goToLearningCenter = () => {
  router.push('/learning')
}

onMounted(() => {
  loadReport()
})
</script>

<style scoped>
.evaluation-page {
  min-height: 100vh;
  background: linear-gradient(135deg, #f5f7fa 0%, #e4e8f0 100%);
}

.page-container {
  padding-top: 80px;
  padding-left: 24px;
  padding-right: 24px;
  padding-bottom: 60px;
  max-width: 1400px;
  margin: 0 auto;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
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

.header-actions {
  display: flex;
  gap: 12px;
}

.header-actions select {
  padding: 10px 16px;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  font-size: 14px;
  outline: none;
}

.refresh-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 20px;
  background: #fff;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  font-size: 14px;
  cursor: pointer;
}

.refresh-btn svg {
  width: 16px;
  height: 16px;
}

/* 综合评分卡片 */
.score-card {
  background: linear-gradient(135deg, #4080ff, #67c23a);
  border-radius: 20px;
  padding: 32px;
  display: flex;
  align-items: center;
  gap: 40px;
  margin-bottom: 24px;
  color: #fff;
}

.score-ring {
  position: relative;
  width: 140px;
  height: 140px;
}

.score-ring svg {
  width: 100%;
  height: 100%;
  transform: rotate(-90deg);
}

.score-content {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  text-align: center;
}

.score-value {
  display: block;
  font-size: 36px;
  font-weight: 700;
}

.score-label {
  font-size: 14px;
  opacity: 0.9;
}

.score-info {
  flex: 1;
  display: flex;
  gap: 32px;
}

.info-item {
  display: flex;
  align-items: center;
  gap: 12px;
}

.info-icon {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.info-icon svg {
  width: 22px;
  height: 22px;
}

.info-icon.blue {
  background: rgba(255, 255, 255, 0.2);
}

.info-icon.green {
  background: rgba(255, 255, 255, 0.2);
}

.info-icon.orange {
  background: rgba(255, 255, 255, 0.2);
}

.info-content {
  display: flex;
  flex-direction: column;
}

.info-value {
  font-size: 20px;
  font-weight: 600;
}

.info-label {
  font-size: 13px;
  opacity: 0.8;
}

/* 统计行 */
.stats-row {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
  margin-bottom: 20px;
}

.stats-card {
  background: #fff;
  border-radius: 16px;
  padding: 24px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.06);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.card-header h2 {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.trend-indicator {
  font-size: 14px;
  font-weight: 600;
  padding: 4px 12px;
  border-radius: 16px;
}

.trend-indicator.positive {
  background: rgba(103, 194, 58, 0.1);
  color: #67c23a;
}

.trend-indicator.negative {
  background: rgba(245, 108, 108, 0.1);
  color: #f56c6c;
}

/* 知识点掌握度 */
.mastery-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.mastery-item {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.mastery-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.mastery-name {
  font-size: 14px;
  color: #303133;
}

.mastery-percent {
  font-size: 14px;
  font-weight: 600;
  color: #4080ff;
}

.mastery-bar {
  height: 8px;
  background: #f5f7fa;
  border-radius: 4px;
  overflow: hidden;
}

.mastery-fill {
  height: 100%;
  border-radius: 4px;
  transition: width 0.5s;
}

.empty-mastery {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 30px;
  color: #909399;
}

.empty-mastery svg {
  width: 40px;
  height: 40px;
  margin-bottom: 10px;
}

/* 学习效率 */
.efficiency-chart {
  display: flex;
  align-items: center;
  gap: 30px;
}

.efficiency-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
}

.efficiency-ring {
  position: relative;
  width: 80px;
  height: 80px;
}

.efficiency-ring svg {
  width: 100%;
  height: 100%;
  transform: rotate(-90deg);
}

.efficiency-value {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  font-size: 18px;
  font-weight: 700;
  color: #4080ff;
}

.efficiency-label {
  font-size: 12px;
  color: #909399;
}

.efficiency-details {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.detail-row {
  display: flex;
  align-items: center;
  gap: 12px;
}

.detail-label {
  font-size: 13px;
  color: #606266;
  width: 70px;
}

.detail-bar {
  flex: 1;
  height: 6px;
  background: #f5f7fa;
  border-radius: 3px;
  overflow: hidden;
}

.detail-fill {
  height: 100%;
  background: #4080ff;
  border-radius: 3px;
}

.detail-fill.quality {
  background: #67c23a;
}

/* 学习趋势 */
.trend-chart {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.chart-container {
  display: flex;
  gap: 12px;
  height: 150px;
}

.chart-bars {
  flex: 1;
  display: flex;
  align-items: flex-end;
  gap: 8px;
  padding-bottom: 24px;
}

.bar-wrapper {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
}

.bar {
  width: 100%;
  background: #e4e7ed;
  border-radius: 4px 4px 0 0;
  min-height: 4px;
  transition: height 0.5s;
}

.bar.highlight {
  background: linear-gradient(180deg, #4080ff, #67c23a);
}

.bar-label {
  font-size: 11px;
  color: #909399;
}

.chart-grid {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  padding-bottom: 24px;
}

.chart-grid span {
  font-size: 11px;
  color: #c0c4cc;
}

.trend-summary {
  display: flex;
  gap: 20px;
}

.summary-item {
  display: flex;
  align-items: center;
  gap: 8px;
}

.summary-label {
  font-size: 13px;
  color: #606266;
}

.summary-value {
  font-size: 16px;
  font-weight: 600;
}

.summary-value.positive {
  color: #67c23a;
}

.summary-value.negative {
  color: #f56c6c;
}

/* 能力分析 */
.ability-analysis {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.ability-section {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.section-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  font-weight: 600;
}

.section-header.strengths {
  color: #67c23a;
}

.section-header.weaknesses {
  color: #f56c6c;
}

.section-header svg {
  width: 14px;
  height: 14px;
}

.ability-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.ability-tag {
  padding: 6px 14px;
  border-radius: 20px;
  font-size: 13px;
}

.ability-tag.strengths {
  background: rgba(103, 194, 58, 0.1);
  color: #67c23a;
}

.ability-tag.weaknesses {
  background: rgba(245, 108, 108, 0.1);
  color: #f56c6c;
}

.empty-tag {
  font-size: 13px;
  color: #c0c4cc;
}

/* 学习建议 */
.suggestions-card {
  background: #fff;
  border-radius: 16px;
  padding: 24px;
  margin-bottom: 24px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.06);
}

.action-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 20px;
  background: linear-gradient(135deg, #4080ff, #67c23a);
  color: #fff;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  cursor: pointer;
}

.action-btn svg {
  width: 16px;
  height: 16px;
}

.suggestions-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.suggestion-item {
  display: flex;
  gap: 12px;
}

.suggestion-icon {
  width: 28px;
  height: 28px;
  background: linear-gradient(135deg, #4080ff, #67c23a);
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.suggestion-icon span {
  font-size: 14px;
  font-weight: 600;
  color: #fff;
}

.suggestion-content p {
  font-size: 14px;
  color: #606266;
  line-height: 1.6;
}

/* 报告列表 */
.reports-section {
  background: #fff;
  border-radius: 16px;
  padding: 24px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.06);
}

.reports-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 16px;
}

.report-card {
  background: #fafafa;
  border-radius: 12px;
  padding: 20px;
}

.report-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.report-type {
  padding: 4px 12px;
  background: rgba(64, 128, 255, 0.1);
  color: #4080ff;
  border-radius: 16px;
  font-size: 12px;
}

.report-date {
  font-size: 12px;
  color: #909399;
}

.report-score {
  display: flex;
  align-items: baseline;
  gap: 6px;
  margin-bottom: 12px;
}

.report-score .score {
  font-size: 28px;
  font-weight: 700;
  color: #4080ff;
}

.report-score .score-label {
  font-size: 12px;
  color: #909399;
}

.report-summary {
  font-size: 13px;
  color: #606266;
  margin-bottom: 16px;
  line-height: 1.5;
}

.view-report-btn {
  width: 100%;
  padding: 10px;
  background: #fff;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  font-size: 13px;
  color: #4080ff;
  cursor: pointer;
  transition: all 0.2s;
}

.view-report-btn:hover {
  background: rgba(64, 128, 255, 0.05);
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
  .stats-row {
    grid-template-columns: 1fr;
  }
  
  .score-card {
    flex-direction: column;
    text-align: center;
  }
  
  .score-info {
    width: 100%;
    justify-content: space-around;
  }
}
</style>
