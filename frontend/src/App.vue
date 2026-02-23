<template>
  <div class="app-container">
    <!-- 顶部导航 -->
    <header class="header">
      <div class="header-left">
        <h1 class="logo">舆情分析平台</h1>
      </div>
      <div class="header-right">
        <button class="btn btn-primary" @click="handleCollect">
          采集数据
        </button>
      </div>
    </header>
    
    <div class="main-layout">
      <!-- 侧边导航 -->
      <aside class="sidebar">
        <nav class="nav">
          <router-link to="/" class="nav-item" :class="{ active: $route.path === '/' }">
            <span class="nav-icon">📊</span>
            <span>仪表盘</span>
          </router-link>
          <router-link to="/posts" class="nav-item" :class="{ active: $route.path === '/posts' }">
            <span class="nav-icon">📝</span>
            <span>舆情列表</span>
          </router-link>
          <router-link to="/keywords" class="nav-item" :class="{ active: $route.path === '/keywords' }">
            <span class="nav-icon">🔑</span>
            <span>关键词监控</span>
          </router-link>
          <router-link to="/reports" class="nav-item" :class="{ active: $route.path === '/reports' }">
            <span class="nav-icon">📄</span>
            <span>报告中心</span>
          </router-link>
        </nav>
      </aside>
      
      <!-- 主内容区 -->
      <main class="content">
        <router-view />
      </main>
    </div>
  </div>
</template>

<script setup>
import { useAppStore } from './stores/app'
import { ElMessage } from 'element-plus'

const store = useAppStore()

const handleCollect = async () => {
  try {
    const result = await store.collectData()
    ElMessage.success(result.message)
  } catch (e) {
    ElMessage.error('采集失败')
  }
}
</script>

<style scoped>
.app-container {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.header {
  background: #fff;
  padding: 0 24px;
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  box-shadow: 0 1px 4px rgba(0,0,0,0.1);
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 100;
}

.logo {
  font-size: 20px;
  font-weight: 600;
  color: #3b82f6;
  margin: 0;
}

.btn {
  padding: 8px 16px;
  border-radius: 6px;
  border: none;
  cursor: pointer;
  font-size: 14px;
}

.btn-primary {
  background: #3b82f6;
  color: #fff;
}

.btn-primary:hover {
  background: #2563eb;
}

.main-layout {
  display: flex;
  margin-top: 60px;
  min-height: calc(100vh - 60px);
}

.sidebar {
  width: 200px;
  background: #fff;
  position: fixed;
  top: 60px;
  left: 0;
  bottom: 0;
  border-right: 1px solid #e5e7eb;
  padding: 16px 0;
}

.nav {
  display: flex;
  flex-direction: column;
}

.nav-item {
  display: flex;
  align-items: center;
  padding: 12px 24px;
  color: #6b7280;
  text-decoration: none;
  transition: all 0.2s;
}

.nav-item:hover {
  background: #f3f4f6;
  color: #3b82f6;
}

.nav-item.active {
  background: #eff6ff;
  color: #3b82f6;
  border-right: 3px solid #3b82f6;
}

.nav-icon {
  margin-right: 8px;
}

.content {
  flex: 1;
  margin-left: 200px;
  padding: 24px;
  background: #f3f4f6;
  min-height: calc(100vh - 60px);
}
</style>
