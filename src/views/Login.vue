<template>
  <div class="login-page">
    <div class="login-container">
      <div class="login-header">
        <div class="logo">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/>
          </svg>
        </div>
        <h1 class="title">个性化学习多智能体系统</h1>
        <p class="subtitle">智能驱动，个性化学习体验</p>
      </div>

      <div class="login-form">
        <el-form :model="form" ref="formRef" label-width="0">
          <el-form-item prop="username">
            <el-input 
              v-model="form.username" 
              placeholder="请输入用户名"
              prefix-icon="User"
              size="large"
            />
          </el-form-item>
          <el-form-item prop="password">
            <el-input 
              v-model="form.password" 
              type="password"
              placeholder="请输入密码"
              prefix-icon="Lock"
              size="large"
              show-password
            />
          </el-form-item>
          <el-form-item>
            <el-button 
              type="primary" 
              size="large" 
              class="login-btn"
              :loading="loading"
              @click="handleLogin"
            >
              {{ loading ? '登录中...' : '登 录' }}
            </el-button>
          </el-form-item>
        </el-form>
        <div class="login-links">
          <a href="#">忘记密码?</a>
          <span class="divider">|</span>
          <a href="#">注册账号</a>
        </div>
      </div>

      <div class="login-footer">
        <p>© 2024 个性化学习多智能体系统. All rights reserved.</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'

const router = useRouter()
const userStore = useUserStore()

const form = ref({
  username: '',
  password: ''
})

const formRef = ref(null)
const loading = ref(false)

const handleLogin = async () => {
  loading.value = true
  
  await new Promise(resolve => setTimeout(resolve, 1000))
  
  userStore.login({
    username: form.value.username || '学习者',
    email: 'user@example.com'
  }, 'mock-token-12345')
  
  router.push('/home')
  loading.value = false
}
</script>

<style scoped>
.login-page {
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
}

.login-container {
  width: 100%;
  max-width: 420px;
  background: #fff;
  border-radius: 16px;
  padding: 48px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.15);
}

.login-header {
  text-align: center;
  margin-bottom: 40px;
}

.logo {
  width: 80px;
  height: 80px;
  margin: 0 auto 20px;
  background: linear-gradient(135deg, #4080ff, #67c23a);
  border-radius: 20px;
  display: flex;
  align-items: center;
  justify-content: center;

  svg {
    width: 40px;
    height: 40px;
    color: #fff;
  }
}

.title {
  font-size: 24px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 8px;
}

.subtitle {
  font-size: 14px;
  color: #909399;
}

.login-form {
  margin-bottom: 32px;
}

.login-btn {
  width: 100%;
  height: 44px;
  font-size: 16px;
  font-weight: 500;
  background: linear-gradient(135deg, #4080ff, #67c23a);
  border: none;

  &:hover {
    background: linear-gradient(135deg, #3070ef, #57b22a);
  }
}

.login-links {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 16px;
  font-size: 14px;
  color: #909399;

  a {
    color: #4080ff;
    text-decoration: none;

    &:hover {
      text-decoration: underline;
    }
  }

  .divider {
    color: #e4e7ed;
  }
}

.login-footer {
  text-align: center;
  padding-top: 24px;
  border-top: 1px solid #f2f6fc;

  p {
    font-size: 12px;
    color: #c0c4cc;
  }
}
</style>