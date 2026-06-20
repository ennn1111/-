<template>
  <nav class="navbar">
    <div class="navbar-container">
      <div class="navbar-brand" @click="goHome">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/>
        </svg>
        <span>智学助手</span>
      </div>
      <div class="navbar-menu">
        <a 
          v-for="item in menuItems" 
          :key="item.path"
          :href="item.path"
          class="navbar-item"
          :class="{ active: currentPath === item.path }"
        >
          <svg :viewBox="item.iconViewBox" fill="none" stroke="currentColor" stroke-width="2">
            <path :d="item.iconPath"/>
          </svg>
          <span>{{ item.label }}</span>
        </a>
      </div>
      <div class="navbar-user">
        <div class="user-avatar" @click="toggleUserMenu">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/>
            <circle cx="12" cy="7" r="4"/>
          </svg>
        </div>
        <div v-if="showUserMenu" class="user-menu">
          <a href="/profile" class="menu-item">个人中心</a>
          <a href="#" class="menu-item" @click="handleLogout">退出登录</a>
        </div>
      </div>
    </div>
  </nav>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'

const router = useRouter()
const userStore = useUserStore()

const currentPath = ref('/home')
const showUserMenu = ref(false)

const menuItems = [
  { path: '/home', label: '首页', iconViewBox: '0 0 24 24', iconPath: 'M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z M9 22l3-3 3 3' },
  { path: '/profile-builder', label: '学习画像', iconViewBox: '0 0 24 24', iconPath: 'M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z' },
  { path: '/learning-path', label: '学习路径', iconViewBox: '0 0 24 24', iconPath: 'M13 10V3L4 14h7v7l9-11h-7z' },
  { path: '/qa-panel', label: '智能答疑', iconViewBox: '0 0 24 24', iconPath: 'M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z' },
  { path: '/learning', label: '学习中心', iconViewBox: '0 0 24 24', iconPath: 'M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z' },
  { path: '/resources', label: '资源中心', iconViewBox: '0 0 24 24', iconPath: 'M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16zM13 2.26l6 3.6v9.27l-6 3.6-6-3.6V5.86l6-3.6z' },
  { path: '/evaluation', label: '评估报告', iconViewBox: '0 0 24 24', iconPath: 'M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z' }
]

const goHome = () => {
  router.push('/home')
}

const toggleUserMenu = () => {
  showUserMenu.value = !showUserMenu.value
}

const handleLogout = () => {
  userStore.logout()
  router.push('/')
}

const handleRouteChange = () => {
  currentPath.value = router.currentRoute.value.path
}

const handleClickOutside = (e) => {
  const userMenu = document.querySelector('.user-menu')
  if (userMenu && !userMenu.contains(e.target)) {
    showUserMenu.value = false
  }
}

onMounted(() => {
  currentPath.value = router.currentRoute.value.path
  router.afterEach(handleRouteChange)
  document.addEventListener('click', handleClickOutside)
})

onUnmounted(() => {
  document.removeEventListener('click', handleClickOutside)
})
</script>

<style scoped>
.navbar {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  height: 60px;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
  z-index: 100;
}

.navbar-container {
  max-width: 1400px;
  margin: 0 auto;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
}

.navbar-brand {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 20px;
  font-weight: 600;
  color: #4080ff;
  cursor: pointer;
  transition: opacity 0.3s ease;

  &:hover {
    opacity: 0.8;
  }

  svg {
    width: 28px;
    height: 28px;
  }
}

.navbar-menu {
  display: flex;
  gap: 8px;
}

.navbar-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 20px;
  border-radius: 8px;
  color: #606266;
  text-decoration: none;
  font-size: 14px;
  font-weight: 500;
  transition: all 0.3s ease;

  svg {
    width: 18px;
    height: 18px;
  }

  &:hover {
    background: rgba(64, 128, 255, 0.08);
    color: #4080ff;
  }

  &.active {
    background: rgba(64, 128, 255, 0.1);
    color: #4080ff;
  }
}

.navbar-user {
  position: relative;
}

.user-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: linear-gradient(135deg, #4080ff, #67c23a);
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: transform 0.3s ease;

  svg {
    width: 20px;
    height: 20px;
    color: #fff;
  }

  &:hover {
    transform: scale(1.05);
  }
}

.user-menu {
  position: absolute;
  top: 50px;
  right: 0;
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.12);
  padding: 8px;
  min-width: 140px;
}

.menu-item {
  display: block;
  padding: 10px 16px;
  color: #606266;
  text-decoration: none;
  font-size: 14px;
  border-radius: 6px;
  transition: all 0.3s ease;

  &:hover {
    background: rgba(64, 128, 255, 0.08);
    color: #4080ff;
  }
}
</style>