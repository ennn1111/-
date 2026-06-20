import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useChatStore = defineStore('chat', () => {
  const messages = ref([])
  const isTyping = ref(false)
  const currentAgent = ref(null)

  const addMessage = (message) => {
    messages.value.push(message)
  }

  const setTyping = (typing) => {
    isTyping.value = typing
  }

  const setCurrentAgent = (agent) => {
    currentAgent.value = agent
  }

  const clearMessages = () => {
    messages.value = []
  }

  return {
    messages,
    isTyping,
    currentAgent,
    addMessage,
    setTyping,
    setCurrentAgent,
    clearMessages
  }
})