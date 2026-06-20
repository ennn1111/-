<template>
  <div class="card-item" :class="{ 'card-item-hover': hoverable }" @click="handleClick">
    <div v-if="image" class="card-image">
      <img :src="image" :alt="title" />
    </div>
    <div class="card-content">
      <div v-if="badge" class="card-badge" :type="badgeType">{{ badge }}</div>
      <h3 class="card-title">{{ title }}</h3>
      <p class="card-desc">{{ description }}</p>
      <div class="card-meta">
        <slot name="meta"></slot>
      </div>
    </div>
    <div v-if="showArrow" class="card-arrow">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <path d="M5 12h14M12 5l7 7-7 7"/>
      </svg>
    </div>
  </div>
</template>

<script setup>
defineProps({
  title: {
    type: String,
    required: true
  },
  description: {
    type: String,
    default: ''
  },
  image: {
    type: String,
    default: ''
  },
  badge: {
    type: String,
    default: ''
  },
  badgeType: {
    type: String,
    default: 'primary'
  },
  hoverable: {
    type: Boolean,
    default: true
  },
  showArrow: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['click'])

const handleClick = () => {
  emit('click')
}
</script>

<style scoped>
.card-item {
  background: #ffffff;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  padding: 20px;
  display: flex;
  align-items: center;
  gap: 16px;
  transition: all 0.3s ease;
  cursor: pointer;
}

.card-item-hover:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
}

.card-image {
  flex-shrink: 0;
  width: 80px;
  height: 80px;
  border-radius: 12px;
  overflow: hidden;
  background: #f5f7fa;
}

.card-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.card-content {
  flex: 1;
  min-width: 0;
}

.card-badge {
  display: inline-block;
  padding: 4px 12px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 500;
  margin-bottom: 8px;

  &[type="primary"] {
    background: rgba(64, 128, 255, 0.1);
    color: #4080ff;
  }

  &[type="success"] {
    background: rgba(103, 194, 58, 0.1);
    color: #67c23a;
  }

  &[type="warning"] {
    background: rgba(230, 162, 60, 0.1);
    color: #e6a23c;
  }

  &[type="danger"] {
    background: rgba(245, 108, 108, 0.1);
    color: #f56c6c;
  }
}

.card-title {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 6px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.card-desc {
  font-size: 14px;
  color: #909399;
  line-height: 1.5;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  margin-bottom: 8px;
}

.card-meta {
  font-size: 12px;
  color: #c0c4cc;
  display: flex;
  gap: 16px;
}

.card-arrow {
  flex-shrink: 0;
  width: 24px;
  height: 24px;
  color: #c0c4cc;
  transition: color 0.3s ease;
}

.card-item-hover:hover .card-arrow {
  color: #4080ff;
}
</style>