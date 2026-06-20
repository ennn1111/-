<template>
  <div class="resources-page">
    <NavBar />
    <div class="resources-content">
      <div class="page-header">
        <h1>资源中心</h1>
        <p>探索丰富的学习资源，助力您的学习之旅</p>
      </div>

      <div class="filter-bar">
        <div class="search-box">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="11" cy="11" r="8"/>
            <path d="M21 21l-4.35-4.35"/>
          </svg>
          <input type="text" v-model="searchQuery" placeholder="搜索资源..." />
        </div>
        <div class="filter-tabs">
          <button 
            v-for="tab in filterTabs" 
            :key="tab.value"
            class="filter-tab"
            :class="{ active: activeFilter === tab.value }"
            @click="activeFilter = tab.value"
          >
            {{ tab.label }}
          </button>
        </div>
        <div class="sort-select">
          <select v-model="sortBy">
            <option value="latest">最新发布</option>
            <option value="popular">最受欢迎</option>
            <option value="duration">时长排序</option>
          </select>
        </div>
      </div>

      <div class="resources-grid">
        <div 
          v-for="resource in filteredResources" 
          :key="resource.id"
          class="resource-card"
          @click="viewResource(resource.id)"
        >
          <div class="resource-image">
            <img :src="resource.image" :alt="resource.title" />
            <div class="resource-duration">{{ resource.duration }}</div>
            <div class="resource-type">{{ resource.type }}</div>
          </div>
          <div class="resource-content">
            <div class="resource-tags">
              <span v-for="tag in resource.tags" :key="tag" class="resource-tag">{{ tag }}</span>
            </div>
            <h3>{{ resource.title }}</h3>
            <p>{{ resource.description }}</p>
            <div class="resource-meta">
              <div class="meta-item">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z"/>
                </svg>
                <span>{{ resource.author }}</span>
              </div>
              <div class="meta-item">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/>
                  <circle cx="12" cy="12" r="3"/>
                </svg>
                <span>{{ resource.views }}次浏览</span>
              </div>
            </div>
            <div class="resource-stats">
              <div class="stat">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M20 11.08V14c0 .895-.359 1.754-.988 2.386l-4.995 3.11A4 4 0 0111 21.71V16.5a4 4 0 001.172-7.83l3.995-2.438A4 4 0 0120 11.08z"/>
                </svg>
                <span>{{ resource.likes }}</span>
              </div>
              <div class="stat">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M17 3a2.828 2.828 0 114 4L7.5 20.5 2 22l1.5-5.5L17 3z"/>
                </svg>
                <span>{{ resource.rating }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div class="pagination-bar">
        <button class="page-btn" :disabled="currentPage === 1">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M15 19l-7-7 7-7"/>
          </svg>
        </button>
        <button 
          v-for="page in visiblePages" 
          :key="page"
          class="page-btn"
          :class="{ active: currentPage === page }"
          @click="currentPage = page"
        >
          {{ page }}
        </button>
        <button class="page-btn" :disabled="currentPage === totalPages">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M9 5l7 7-7 7"/>
          </svg>
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import NavBar from '../components/NavBar.vue'

const searchQuery = ref('')
const activeFilter = ref('all')
const sortBy = ref('latest')
const currentPage = ref(1)
const pageSize = 6

const filterTabs = [
  { label: '全部', value: 'all' },
  { label: '视频课程', value: 'video' },
  { label: '文档资料', value: 'document' },
  { label: '代码资源', value: 'code' },
  { label: '数据集', value: 'dataset' }
]

const resources = ref([
  {
    id: 1,
    title: '深度学习入门实战课程',
    description: '从零开始学习深度学习，涵盖神经网络、CNN、RNN等核心内容',
    image: 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=deep%20learning%20course%20neural%20network&image_size=landscape_4_3',
    type: '视频课程',
    duration: '12小时',
    tags: ['AI', '深度学习'],
    author: '张教授',
    views: '12.5k',
    likes: 892,
    rating: 4.9
  },
  {
    id: 2,
    title: 'Python数据分析手册',
    description: '全面介绍Python数据分析工具，包括NumPy、Pandas、Matplotlib',
    image: 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=python%20data%20analysis%20manual%20charts&image_size=landscape_4_3',
    type: '文档资料',
    duration: '8小时',
    tags: ['Python', '数据分析'],
    author: '李老师',
    views: '8.3k',
    likes: 654,
    rating: 4.8
  },
  {
    id: 3,
    title: '机器学习算法实现合集',
    description: '包含常用机器学习算法的Python实现代码，适合学习参考',
    image: 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=machine%20learning%20code%20algorithms&image_size=landscape_4_3',
    type: '代码资源',
    duration: '5小时',
    tags: ['机器学习', '代码'],
    author: '王工程师',
    views: '6.2k',
    likes: 423,
    rating: 4.7
  },
  {
    id: 4,
    title: '自然语言处理入门指南',
    description: '系统学习NLP基础知识，包括词向量、文本分类、情感分析',
    image: 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=natural%20language%20processing%20nlp&image_size=landscape_4_3',
    type: '视频课程',
    duration: '10小时',
    tags: ['NLP', 'AI'],
    author: '陈研究员',
    views: '9.1k',
    likes: 721,
    rating: 4.8
  },
  {
    id: 5,
    title: '计算机视觉数据集汇总',
    description: '收集整理常用的计算机视觉数据集，包含图像分类、目标检测等',
    image: 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=computer%20vision%20dataset%20images&image_size=landscape_4_3',
    type: '数据集',
    duration: '',
    tags: ['CV', '数据集'],
    author: '刘教授',
    views: '4.8k',
    likes: 312,
    rating: 4.6
  },
  {
    id: 6,
    title: 'PyTorch官方教程中文版',
    description: 'PyTorch官方教程的中文翻译版本，帮助中文学习者入门',
    image: 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=pytorch%20tutorial%20deep%20learning&image_size=landscape_4_3',
    type: '文档资料',
    duration: '6小时',
    tags: ['PyTorch', '教程'],
    author: '社区贡献',
    views: '15.2k',
    likes: 987,
    rating: 4.9
  },
  {
    id: 7,
    title: '强化学习实战项目',
    description: '基于OpenAI Gym的强化学习项目实战，包含DQN、PPO等算法',
    image: 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=reinforcement%20learning%20game%20AI&image_size=landscape_4_3',
    type: '代码资源',
    duration: '7小时',
    tags: ['强化学习', '代码'],
    author: '赵博士',
    views: '5.6k',
    likes: 456,
    rating: 4.7
  },
  {
    id: 8,
    title: '知识图谱入门与实践',
    description: '学习知识图谱的基本概念和构建方法，附实战项目',
    image: 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=knowledge%20graph%20network%20visualization&image_size=landscape_4_3',
    type: '视频课程',
    duration: '9小时',
    tags: ['知识图谱', 'AI'],
    author: '孙研究员',
    views: '7.4k',
    likes: 567,
    rating: 4.8
  }
])

const filteredResources = computed(() => {
  let result = resources.value

  if (searchQuery.value) {
    const query = searchQuery.value.toLowerCase()
    result = result.filter(r => 
      r.title.toLowerCase().includes(query) || 
      r.description.toLowerCase().includes(query)
    )
  }

  if (activeFilter.value !== 'all') {
    const typeMap = {
      video: '视频课程',
      document: '文档资料',
      code: '代码资源',
      dataset: '数据集'
    }
    result = result.filter(r => r.type === typeMap[activeFilter.value])
  }

  const sortMap = {
    latest: () => -1,
    popular: (a, b) => parseInt(b.views) - parseInt(a.views),
    duration: (a, b) => {
      const durA = a.duration ? parseInt(a.duration) || 0 : 0
      const durB = b.duration ? parseInt(b.duration) || 0 : 0
      return durB - durA
    }
  }

  if (sortBy.value !== 'latest') {
    result = [...result].sort(sortMap[sortBy.value])
  }

  return result
})

const totalPages = computed(() => Math.ceil(filteredResources.value.length / pageSize))

const visiblePages = computed(() => {
  const pages = []
  const total = totalPages.value
  const current = currentPage.value
  
  if (total <= 5) {
    for (let i = 1; i <= total; i++) pages.push(i)
  } else {
    if (current <= 3) {
      pages.push(1, 2, 3, 4, 5)
    } else if (current >= total - 2) {
      pages.push(total - 4, total - 3, total - 2, total - 1, total)
    } else {
      pages.push(current - 2, current - 1, current, current + 1, current + 2)
    }
  }
  
  return pages
})

const viewResource = (id) => {
  console.log('查看资源:', id)
}
</script>

<style scoped>
.resources-page {
  min-height: 100vh;
  background: #f5f7fa;
}

.resources-content {
  padding-top: 80px;
  max-width: 1400px;
  margin: 0 auto;
  padding-left: 24px;
  padding-right: 24px;
}

.page-header {
  margin-bottom: 32px;

  h1 {
    font-size: 32px;
    font-weight: 700;
    color: #303133;
    margin-bottom: 8px;
  }

  p {
    font-size: 16px;
    color: #909399;
  }
}

.filter-bar {
  display: flex;
  align-items: center;
  gap: 20px;
  margin-bottom: 32px;
  padding: 16px 20px;
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
}

.search-box {
  flex: 1;
  max-width: 300px;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 16px;
  background: #f5f7fa;
  border-radius: 8px;

  svg {
    width: 16px;
    height: 16px;
    color: #909399;
  }

  input {
    flex: 1;
    border: none;
    background: transparent;
    font-size: 14px;
    outline: none;

    &::placeholder {
      color: #c0c4cc;
    }
  }
}

.filter-tabs {
  display: flex;
  gap: 8px;
}

.filter-tab {
  padding: 8px 20px;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  color: #606266;
  background: transparent;
  cursor: pointer;
  transition: all 0.3s ease;

  &:hover {
    background: #f5f7fa;
  }

  &.active {
    background: #4080ff;
    color: #fff;
  }
}

.sort-select {
  padding: 8px 12px;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  font-size: 14px;
  color: #606266;
  outline: none;
  cursor: pointer;
}

.resources-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 24px;
  margin-bottom: 40px;
}

.resource-card {
  background: #fff;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  cursor: pointer;
  transition: all 0.3s ease;

  &:hover {
    transform: translateY(-4px);
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
  }
}

.resource-image {
  position: relative;
  height: 180px;

  img {
    width: 100%;
    height: 100%;
    object-fit: cover;
  }
}

.resource-duration {
  position: absolute;
  bottom: 8px;
  right: 8px;
  padding: 4px 10px;
  background: rgba(0, 0, 0, 0.6);
  color: #fff;
  border-radius: 4px;
  font-size: 12px;
}

.resource-type {
  position: absolute;
  top: 12px;
  left: 12px;
  padding: 4px 10px;
  background: rgba(64, 128, 255, 0.9);
  color: #fff;
  border-radius: 4px;
  font-size: 12px;
}

.resource-content {
  padding: 20px;
}

.resource-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-bottom: 12px;
}

.resource-tag {
  padding: 3px 10px;
  background: rgba(64, 128, 255, 0.1);
  color: #4080ff;
  border-radius: 4px;
  font-size: 11px;
}

.resource-content h3 {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 8px;
  line-height: 1.4;
}

.resource-content p {
  font-size: 13px;
  color: #909399;
  line-height: 1.5;
  margin-bottom: 14px;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.resource-meta {
  display: flex;
  gap: 20px;
  margin-bottom: 14px;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  color: #909399;

  svg {
    width: 14px;
    height: 14px;
  }
}

.resource-stats {
  display: flex;
  justify-content: space-between;
  padding-top: 14px;
  border-top: 1px solid #f2f6fc;
}

.stat {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  color: #606266;

  svg {
    width: 16px;
    height: 16px;
    color: #e6a23c;
  }
}

.pagination-bar {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 8px;
}

.page-btn {
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  border: none;
  border-radius: 8px;
  background: #fff;
  font-size: 14px;
  color: #606266;
  cursor: pointer;
  transition: all 0.3s ease;

  svg {
    width: 14px;
    height: 14px;
  }

  &:hover:not(:disabled) {
    background: #f5f7fa;
  }

  &.active {
    background: #4080ff;
    color: #fff;
  }

  &:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }
}
</style>