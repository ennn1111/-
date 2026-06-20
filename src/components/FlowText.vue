<template>
  <div class="flow-text-container">
    <span ref="textRef" class="flow-text-content" v-html="displayText"></span>
    <span v-if="isTyping" class="cursor">|</span>
  </div>
</template>

<script setup>
import { ref, watch, onMounted, onUnmounted } from 'vue'

const props = defineProps({
  text: {
    type: String,
    default: ''
  },
  speed: {
    type: Number,
    default: 50
  },
  autoStart: {
    type: Boolean,
    default: true
  }
})

const emit = defineEmits(['complete'])

const displayText = ref('')
const isTyping = ref(false)
const textRef = ref(null)
let timer = null

const startTyping = () => {
  if (!props.text) return
  
  displayText.value = ''
  isTyping.value = true
  let index = 0
  
  if (timer) clearInterval(timer)
  
  timer = setInterval(() => {
    if (index < props.text.length) {
      displayText.value += props.text[index]
      index++
      if (textRef.value) {
        textRef.value.scrollIntoView({ behavior: 'smooth', block: 'nearest' })
      }
    } else {
      clearInterval(timer)
      isTyping.value = false
      emit('complete')
    }
  }, props.speed)
}

watch(() => props.text, () => {
  if (props.autoStart) {
    startTyping()
  }
})

onMounted(() => {
  if (props.autoStart && props.text) {
    startTyping()
  }
})

onUnmounted(() => {
  if (timer) clearInterval(timer)
})

defineExpose({
  startTyping
})
</script>

<style scoped>
.flow-text-container {
  display: inline;
  font-size: 14px;
  line-height: 1.8;
  color: #303133;
}

.flow-text-content {
  white-space: pre-wrap;
  word-break: break-word;
}

.cursor {
  animation: blink 1s infinite;
  color: #4080ff;
}

@keyframes blink {
  0%, 50% {
    opacity: 1;
  }
  51%, 100% {
    opacity: 0;
  }
}
</style>