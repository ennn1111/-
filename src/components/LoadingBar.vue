<template>
  <div v-if="visible" class="loading-bar">
    <div class="loading-bar-progress" :style="{ width: `${percentage}%` }"></div>
  </div>
</template>

<script setup>
defineProps({
  visible: {
    type: Boolean,
    default: false
  },
  percentage: {
    type: Number,
    default: 0
  }
})
</script>

<style scoped>
.loading-bar {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 3px;
  background: rgba(64, 128, 255, 0.1);
  z-index: 9999;
}

.loading-bar-progress {
  height: 100%;
  background: linear-gradient(90deg, #4080ff, #67c23a);
  transition: width 0.3s ease;
  border-radius: 0 2px 2px 0;
}
</style>