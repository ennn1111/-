<template>
  <Teleport to="body">
    <!-- 全局加载遮罩 -->
    <Transition name="fade">
      <div v-if="appStore.loading" class="global-loading-overlay">
        <div class="loading-content">
          <div class="loading-spinner"></div>
          <p>{{ appStore.loadingText }}</p>
        </div>
      </div>
    </Transition>
    
    <!-- 消息提示 -->
    <div class="message-container">
      <TransitionGroup name="message">
        <div 
          v-for="msg in appStore.messages" 
          :key="msg.id"
          class="message-item"
          :class="msg.type"
        >
          <div class="message-icon">
            <svg v-if="msg.type === 'success'" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"/>
            </svg>
            <svg v-else-if="msg.type === 'error'" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M10 14l2-2m0 0l2-2m-2 2l-2-2m2 2l2 2m7-2a9 9 0 11-18 0 9 9 0 0118 0z"/>
            </svg>
            <svg v-else-if="msg.type === 'warning'" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"/>
            </svg>
            <svg v-else viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/>
            </svg>
          </div>
          <span class="message-content">{{ msg.content }}</span>
          <button class="message-close" @click="appStore.removeMessage(msg.id)">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M6 18L18 6M6 6l12 12"/>
            </svg>
          </button>
        </div>
      </TransitionGroup>
    </div>
    
    <!-- 确认对话框 -->
    <Transition name="fade">
      <div v-if="appStore.confirmDialog.show" class="confirm-overlay" @click.self="appStore.cancelAction">
        <div class="confirm-dialog">
          <div class="confirm-header">
            <div class="confirm-icon" :class="appStore.confirmDialog.type">
              <svg v-if="appStore.confirmDialog.type === 'warning'" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"/>
              </svg>
              <svg v-else-if="appStore.confirmDialog.type === 'danger'" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M19 7l-.867 12.142A2 2 0 0 1 16.138 21H7.862a2 2 0 0 1-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 0 0-1-1h-4a1 1 0 0 0-1 1v3M4 7h16"/>
              </svg>
              <svg v-else viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M8.228 9c.549-1.165 2.03-2 3.772-2 2.21 0 4 1.343 4 3 0 1.4-1.278 2.575-3.006 2.907-.542.104-.994.54-.994 1.093m0 3h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/>
              </svg>
            </div>
            <h3>{{ appStore.confirmDialog.title }}</h3>
          </div>
          <div class="confirm-body">
            <p>{{ appStore.confirmDialog.message }}</p>
          </div>
          <div class="confirm-footer">
            <button class="btn cancel" @click="appStore.cancelAction">取消</button>
            <button class="btn confirm" :class="appStore.confirmDialog.type" @click="appStore.confirmAction">确定</button>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { useAppStore } from '../stores/app'

const appStore = useAppStore()
</script>

<style scoped>
/* 全局加载遮罩 */
.global-loading-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(255, 255, 255, 0.9);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 9999;
}

.loading-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16px;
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

.loading-content p {
  font-size: 14px;
  color: #606266;
}

/* 消息提示 */
.message-container {
  position: fixed;
  top: 80px;
  left: 50%;
  transform: translateX(-50%);
  z-index: 9998;
  display: flex;
  flex-direction: column;
  gap: 10px;
  pointer-events: none;
}

.message-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px 16px;
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  pointer-events: auto;
  min-width: 280px;
  max-width: 400px;
}

.message-item.success {
  border-left: 4px solid #67c23a;
}

.message-item.error {
  border-left: 4px solid #f56c6c;
}

.message-item.warning {
  border-left: 4px solid #e6a23c;
}

.message-item.info {
  border-left: 4px solid #4080ff;
}

.message-icon {
  flex-shrink: 0;
}

.message-icon svg {
  width: 20px;
  height: 20px;
}

.message-item.success .message-icon { color: #67c23a; }
.message-item.error .message-icon { color: #f56c6c; }
.message-item.warning .message-icon { color: #e6a23c; }
.message-item.info .message-icon { color: #4080ff; }

.message-content {
  flex: 1;
  font-size: 14px;
  color: #303133;
}

.message-close {
  width: 24px;
  height: 24px;
  border: none;
  background: transparent;
  border-radius: 4px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.message-close svg {
  width: 14px;
  height: 14px;
  color: #909399;
}

.message-close:hover {
  background: #f5f7fa;
}

/* 确认对话框 */
.confirm-overlay {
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

.confirm-dialog {
  background: #fff;
  border-radius: 12px;
  width: 100%;
  max-width: 400px;
  overflow: hidden;
}

.confirm-header {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 20px 24px;
  border-bottom: 1px solid #f2f6fc;
}

.confirm-icon {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.confirm-icon svg {
  width: 22px;
  height: 22px;
}

.confirm-icon.warning {
  background: rgba(230, 162, 60, 0.1);
  color: #e6a23c;
}

.confirm-icon.danger {
  background: rgba(245, 108, 108, 0.1);
  color: #f56c6c;
}

.confirm-icon.info {
  background: rgba(64, 128, 255, 0.1);
  color: #4080ff;
}

.confirm-header h3 {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.confirm-body {
  padding: 20px 24px;
}

.confirm-body p {
  font-size: 14px;
  color: #606266;
  line-height: 1.6;
}

.confirm-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  padding: 16px 24px;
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
  background: #4080ff;
  color: #fff;
}

.btn.confirm:hover {
  opacity: 0.9;
}

.btn.confirm.warning {
  background: #e6a23c;
}

.btn.confirm.danger {
  background: #f56c6c;
}

/* 动画 */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

.message-enter-active {
  animation: slideIn 0.3s ease;
}

.message-leave-active {
  animation: slideOut 0.3s ease;
}

@keyframes slideIn {
  from {
    opacity: 0;
    transform: translateY(-20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes slideOut {
  from {
    opacity: 1;
    transform: translateY(0);
  }
  to {
    opacity: 0;
    transform: translateY(-20px);
  }
}
</style>
