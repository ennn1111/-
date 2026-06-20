<template>
  <div class="progress-overlay" v-if="visible">
    <div class="progress-modal">
      <div class="progress-header">
        <h3>{{ title }}</h3>
        <button v-if="cancellable" class="close-btn" @click="handleCancel">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M6 18L18 6M6 6l12 12"/>
          </svg>
        </button>
      </div>
      
      <div class="progress-body">
        <!-- 主进度条 -->
        <div class="main-progress">
          <div class="progress-info">
            <span class="progress-text">{{ currentStep }}</span>
            <span class="progress-percent">{{ Math.round(progress) }}%</span>
          </div>
          <div class="progress-bar">
            <div class="progress-fill" :style="{ width: progress + '%' }"></div>
          </div>
        </div>
        
        <!-- 步骤列表 -->
        <div v-if="steps.length > 0" class="steps-list">
          <div 
            v-for="(step, index) in steps" 
            :key="index"
            class="step-item"
            :class="getStepStatus(index)"
          >
            <div class="step-icon">
              <svg v-if="step.status === 'completed'" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3">
                <path d="M5 13l4 4L19 7"/>
              </svg>
              <svg v-else-if="step.status === 'error'" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3">
                <path d="M6 18L18 6M6 6l12 12"/>
              </svg>
              <div v-else-if="step.status === 'processing'" class="step-spinner"></div>
              <span v-else>{{ index + 1 }}</span>
            </div>
            <div class="step-content">
              <span class="step-name">{{ step.name }}</span>
              <span v-if="step.message" class="step-message">{{ step.message }}</span>
            </div>
          </div>
        </div>
        
        <!-- 详细信息 -->
        <div v-if="details" class="progress-details">
          <p>{{ details }}</p>
        </div>
      </div>
      
      <div v-if="showFooter" class="progress-footer">
        <button 
          v-if="cancellable && !completed" 
          class="btn cancel" 
          @click="handleCancel"
        >
          取消
        </button>
        <button 
          v-if="completed" 
          class="btn confirm" 
          @click="handleComplete"
        >
          完成
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  visible: {
    type: Boolean,
    default: false
  },
  title: {
    type: String,
    default: '处理中'
  },
  progress: {
    type: Number,
    default: 0
  },
  currentStep: {
    type: String,
    default: ''
  },
  steps: {
    type: Array,
    default: () => []
  },
  details: {
    type: String,
    default: ''
  },
  cancellable: {
    type: Boolean,
    default: true
  },
  completed: {
    type: Boolean,
    default: false
  },
  showFooter: {
    type: Boolean,
    default: true
  }
})

const emit = defineEmits(['cancel', 'complete'])

const getStepStatus = (index) => {
  const step = props.steps[index]
  return step?.status || 'pending'
}

const handleCancel = () => {
  emit('cancel')
}

const handleComplete = () => {
  emit('complete')
}
</script>

<style scoped>
.progress-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 9999;
  padding: 24px;
}

.progress-modal {
  background: #fff;
  border-radius: 12px;
  width: 100%;
  max-width: 480px;
  overflow: hidden;
}

.progress-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  border-bottom: 1px solid #f2f6fc;
}

.progress-header h3 {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.close-btn {
  width: 32px;
  height: 32px;
  border: none;
  background: transparent;
  border-radius: 6px;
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

.close-btn:hover {
  background: #f5f7fa;
}

.progress-body {
  padding: 20px;
}

.main-progress {
  margin-bottom: 20px;
}

.progress-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.progress-text {
  font-size: 14px;
  color: #606266;
}

.progress-percent {
  font-size: 14px;
  font-weight: 600;
  color: #4080ff;
}

.progress-bar {
  height: 8px;
  background: #f5f7fa;
  border-radius: 4px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, #4080ff, #67c23a);
  border-radius: 4px;
  transition: width 0.3s ease;
}

.steps-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.step-item {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 10px 12px;
  background: #fafafa;
  border-radius: 8px;
}

.step-item.completed {
  background: rgba(103, 194, 58, 0.05);
}

.step-item.error {
  background: rgba(245, 108, 108, 0.05);
}

.step-item.processing {
  background: rgba(64, 128, 255, 0.05);
}

.step-icon {
  width: 24px;
  height: 24px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  font-weight: 600;
  flex-shrink: 0;
}

.step-item.pending .step-icon {
  background: #e4e7ed;
  color: #909399;
}

.step-item.completed .step-icon {
  background: #67c23a;
  color: #fff;
}

.step-item.completed .step-icon svg {
  width: 14px;
  height: 14px;
}

.step-item.error .step-icon {
  background: #f56c6c;
  color: #fff;
}

.step-item.error .step-icon svg {
  width: 14px;
  height: 14px;
}

.step-item.processing .step-icon {
  background: #4080ff;
  color: #fff;
}

.step-spinner {
  width: 14px;
  height: 14px;
  border: 2px solid #fff;
  border-top-color: transparent;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.step-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.step-name {
  font-size: 14px;
  color: #303133;
}

.step-message {
  font-size: 12px;
  color: #909399;
}

.progress-details {
  margin-top: 16px;
  padding: 12px;
  background: #fafafa;
  border-radius: 8px;
}

.progress-details p {
  font-size: 13px;
  color: #606266;
  line-height: 1.5;
}

.progress-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  padding: 16px 20px;
  background: #fafafa;
}

.btn {
  padding: 10px 20px;
  border: none;
  border-radius: 6px;
  font-size: 14px;
  cursor: pointer;
  transition: all 0.2s;
}

.btn.cancel {
  background: #fff;
  border: 1px solid #e4e7ed;
  color: #606266;
}

.btn.cancel:hover {
  border-color: #4080ff;
  color: #4080ff;
}

.btn.confirm {
  background: linear-gradient(135deg, #4080ff, #67c23a);
  color: #fff;
}

.btn.confirm:hover {
  opacity: 0.9;
}
</style>
