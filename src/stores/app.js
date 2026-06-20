/**
 * 全局状态管理
 * 
 * 提供以下功能：
 * 1. 全局加载状态
 * 2. 全局错误处理
 * 3. 消息提示
 * 4. 确认对话框
 */

import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useAppStore = defineStore('app', () => {
  // 加载状态
  const loading = ref(false)
  const loadingText = ref('加载中...')
  
  // 消息队列
  const messages = ref([])
  let messageId = 0
  
  // 确认对话框
  const confirmDialog = ref({
    show: false,
    title: '',
    message: '',
    type: 'info',
    resolve: null
  })
  
  // 显示加载
  function showLoading(text = '加载中...') {
    loading.value = true
    loadingText.value = text
  }
  
  // 隐藏加载
  function hideLoading() {
    loading.value = false
    loadingText.value = '加载中...'
  }
  
  // 显示消息
  function showMessage(content, type = 'info', duration = 3000) {
    const id = ++messageId
    messages.value.push({
      id,
      content,
      type,
      duration
    })
    
    // 自动移除
    if (duration > 0) {
      setTimeout(() => {
        removeMessage(id)
      }, duration)
    }
    
    return id
  }
  
  // 移除消息
  function removeMessage(id) {
    const index = messages.value.findIndex(m => m.id === id)
    if (index > -1) {
      messages.value.splice(index, 1)
    }
  }
  
  // 成功消息
  function success(content, duration = 3000) {
    return showMessage(content, 'success', duration)
  }
  
  // 错误消息
  function error(content, duration = 5000) {
    return showMessage(content, 'error', duration)
  }
  
  // 警告消息
  function warning(content, duration = 4000) {
    return showMessage(content, 'warning', duration)
  }
  
  // 信息消息
  function info(content, duration = 3000) {
    return showMessage(content, 'info', duration)
  }
  
  // 显示确认对话框
  function showConfirm(title, message, type = 'warning') {
    return new Promise((resolve) => {
      confirmDialog.value = {
        show: true,
        title,
        message,
        type,
        resolve
      }
    })
  }
  
  // 确认
  function confirmAction() {
    if (confirmDialog.value.resolve) {
      confirmDialog.value.resolve(true)
    }
    confirmDialog.value.show = false
  }
  
  // 取消
  function cancelAction() {
    if (confirmDialog.value.resolve) {
      confirmDialog.value.resolve(false)
    }
    confirmDialog.value.show = false
  }
  
  // 处理API错误
  function handleApiError(err, defaultMessage = '操作失败') {
    console.error('API Error:', err)
    
    let errorMessage = defaultMessage
    
    if (err.response) {
      // 服务器返回错误
      const { status, data } = err.response
      errorMessage = data?.msg || data?.message || getDefaultErrorMessage(status)
    } else if (err.request) {
      // 请求发送但无响应
      errorMessage = '网络连接失败，请检查网络'
    } else {
      // 请求配置错误
      errorMessage = err.message || defaultMessage
    }
    
    error(errorMessage)
    return errorMessage
  }
  
  // 获取默认错误消息
  function getDefaultErrorMessage(status) {
    const messages = {
      400: '请求参数错误',
      401: '未授权，请重新登录',
      403: '没有权限访问',
      404: '请求的资源不存在',
      408: '请求超时',
      422: '数据验证失败',
      429: '请求过于频繁，请稍后再试',
      500: '服务器内部错误',
      502: '网关错误',
      503: '服务暂时不可用',
      504: '网关超时'
    }
    return messages[status] || `请求失败 (${status})`
  }
  
  return {
    // 状态
    loading,
    loadingText,
    messages,
    confirmDialog,
    
    // 方法
    showLoading,
    hideLoading,
    showMessage,
    removeMessage,
    success,
    error,
    warning,
    info,
    showConfirm,
    confirmAction,
    cancelAction,
    handleApiError
  }
})
