<template>
  <div id="app">
    <!-- 顶部导航栏 -->
    <header class="main-header">
      <div class="header-container">
        <!-- Logo区域 -->
        <div class="logo-section">
          <div class="logo-icon">🚀</div>
          <h1 class="logo-text">Boss直聘智能助手</h1>
        </div>

        <!-- 导航菜单 -->
        <nav class="main-nav">
          <el-menu
            :default-active="$route.path"
            mode="horizontal"
            :ellipsis="false"
            router
            background-color="transparent"
            text-color="#64748b"
            active-text-color="#6366f1"
            class="header-menu"
          >
            <el-menu-item index="/" class="nav-item">
              <el-icon><House /></el-icon>
              <span>控制台</span>
            </el-menu-item>
            <el-menu-item index="/results" class="nav-item">
              <el-icon><Document /></el-icon>
              <span>搜索结果</span>
            </el-menu-item>
            <el-menu-item index="/tasks" class="nav-item">
              <el-icon><List /></el-icon>
              <span>任务管理</span>
            </el-menu-item>
            <el-menu-item index="/history" class="nav-item">
              <el-icon><Clock /></el-icon>
              <span>历史记录</span>
            </el-menu-item>
            <el-menu-item index="/resume" class="nav-item">
              <el-icon><Document /></el-icon>
              <span>简历管理</span>
            </el-menu-item>
          </el-menu>
        </nav>

        <!-- 状态指示器 -->
        <div class="status-section">
          <div class="status-indicator">
            <div class="status-dot" :class="{ active: crawlerStore.isRunning }"></div>
            <span class="status-text">
              {{ crawlerStore.isRunning ? '运行中' : '空闲' }}
            </span>
          </div>
        </div>
      </div>
    </header>

    <!-- 主要内容区域 -->
    <main class="main-content">
      <div class="content-container">
        <router-view />
      </div>
    </main>

    <!-- 底部 -->
    <footer class="main-footer" v-if="$route.path !== '/'">
      <div class="footer-container">
        <p>&copy; 2025 Boss直聘智能助手系统 | 高效 · 智能 · 专业</p>
      </div>
    </footer>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { useCrawlerStore } from './stores/crawler'

const route = useRoute()
const crawlerStore = useCrawlerStore()

const getPageTitle = () => {
  const titles = {
    '/': '爬虫控制台',
    '/results': '搜索结果',
    '/tasks': '任务管理',
    '/history': '历史记录',
    '/resume': '简历管理'
  }
  return titles[route.path] || 'Boss直聘爬虫'
}

// 初始化WebSocket连接
crawlerStore.initWebSocket()
</script>

<style>
/* 全局样式重置 */
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

/* 隐藏全局滚动条但保持滚动功能 */
html {
  scrollbar-width: none; /* Firefox */
  -ms-overflow-style: none; /* IE 10+ */
}

html::-webkit-scrollbar {
  width: 0; /* Chrome Safari */
}

body {
  scrollbar-width: none; /* Firefox */
  -ms-overflow-style: none; /* IE 10+ */
}

body::-webkit-scrollbar {
  width: 0; /* Chrome Safari */
}

/* 隐藏所有滚动条但保持滚动功能 */
* {
  scrollbar-width: none; /* Firefox */
  -ms-overflow-style: none; /* IE 10+ */
}

*::-webkit-scrollbar {
  width: 0; /* Chrome Safari */
}

#app {
  font-family: 'Inter', 'SF Pro Display', -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif;
  min-height: 100vh;
  background: linear-gradient(135deg, #fafbfc 0%, #f1f5f9 100%);
  background-attachment: fixed;
  overflow-x: hidden; /* 防止水平滚动 */
}

/* 顶部导航栏 */
.main-header {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(20px);
  border-bottom: 1px solid rgba(255, 255, 255, 0.2);
  box-shadow: 0 1px 20px rgba(0, 0, 0, 0.1);
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 1000;
}

.header-container {
  max-width: 2000px;
  margin: 0 auto;
  padding: 0 50px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 72px;
  gap: 30px;
}

/* Logo区域 */
.logo-section {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-shrink: 0;
  min-width: 300px;
}

.logo-icon {
  font-size: 32px;
  filter: drop-shadow(0 2px 4px rgba(0, 0, 0, 0.1));
}

.logo-text {
  font-size: 24px;
  font-weight: 700;
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  margin: 0;
}

/* 导航菜单 */
.main-nav {
  flex: 1;
  display: flex;
  /* justify-content: center; */
  align-items: center;
  overflow: visible;
}

.header-menu {
  border: none !important;
  background: transparent !important;
  width: auto !important;
  display: flex !important;
  justify-content: center !important;
  align-items: center !important;
  height: 72px !important;
  overflow: visible !important;
}

.header-menu .el-menu-item {
  height: 48px !important;
  line-height: 48px !important;
  margin: 0 8px;
  padding: 0 20px !important;
  min-width: 110px;
  border-radius: 12px !important;
  border: none !important;
  transition: all 0.3s ease;
  font-weight: 500;
  font-size: 14px;
  white-space: nowrap;
  overflow: visible;
  display: flex !important;
  align-items: center !important;
  justify-content: center !important;
  flex-shrink: 0;
}

.header-menu .el-menu-item:hover {
  background: rgba(99, 102, 241, 0.08) !important;
  color: #6366f1 !important;
  transform: translateY(-1px);
}

.header-menu .el-menu-item.is-active {
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%) !important;
  color: white !important;
  box-shadow: 0 2px 8px rgba(99, 102, 241, 0.2);
}

.header-menu .el-menu-item .el-icon {
  margin-right: 6px;
}

/* 状态指示器 */
.status-section {
  display: flex;
  align-items: center;
  flex-shrink: 0;
  min-width: 140px;
  justify-content: flex-end;
}

.status-indicator {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 16px;
  background: rgba(255, 255, 255, 0.8);
  border-radius: 20px;
  border: 1px solid rgba(255, 255, 255, 0.3);
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #94a3b8;
  transition: all 0.3s ease;
}

.status-dot.active {
  background: #10b981;
  box-shadow: 0 0 0 2px rgba(16, 185, 129, 0.3);
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.7; }
}

.status-text {
  font-size: 14px;
  font-weight: 500;
  color: #475569;
}

/* 主要内容区域 */
.main-content {
  min-height: calc(100vh - 72px);
  padding: 112px 0 40px 0; /* 顶部增加72px导航栏高度 + 40px间距 */
}

.content-container {
  max-width: 2000px;
  margin: 0 auto;
  padding: 0 50px;
}

/* 底部 */
.main-footer {
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(20px);
  border-top: 1px solid rgba(255, 255, 255, 0.2);
  padding: 24px 0;
  margin-top: 60px;
}

.footer-container {
  max-width: 2000px;
  margin: 0 auto;
  padding: 0 50px;
  text-align: center;
}

.footer-container p {
  color: #64748b;
  font-size: 14px;
  font-weight: 400;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .header-container {
    padding: 0 20px;
    height: 64px;
  }
  
  .logo-text {
    font-size: 20px;
  }
  
  .logo-icon {
    font-size: 28px;
  }
  
  .main-nav {
    display: none;
  }
  
  .content-container {
    padding: 0 20px;
  }
  
  .footer-container {
    padding: 0 20px;
  }
  
  .main-content {
    padding: 20px 0;
  }
}

@media (max-width: 1300px) {
  .header-container {
    padding: 0 30px;
    gap: 20px;
  }
  
  .logo-section {
    min-width: 250px;
  }
  
  .header-menu .el-menu-item {
    margin: 0 6px;
    padding: 0 16px !important;
    min-width: 100px;
    font-size: 13px;
  }
  
  .status-section {
    min-width: 120px;
  }
}

@media (max-width: 900px) {
  .header-menu .el-menu-item span {
    display: none;
  }
  
  .header-menu .el-menu-item {
    width: 48px;
    min-width: 48px;
    padding: 0 !important;
    margin: 0 6px;
    text-align: center;
  }
  
  .logo-section {
    min-width: 200px;
  }
  
  .status-section {
    min-width: 100px;
  }
}

/* 卡片和内容区域全局样式 */
.el-card {
  border-radius: 16px !important;
  border: none !important;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08) !important;
  background: rgba(255, 255, 255, 0.95) !important;
  backdrop-filter: blur(20px) !important;
}

.el-card__header {
  border-bottom: 1px solid rgba(0, 0, 0, 0.06) !important;
  padding: 20px 24px !important;
  background: transparent !important;
}

.el-card__body {
  padding: 24px !important;
}

/* 按钮样式优化 */
.el-button--primary {
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%) !important;
  border: none !important;
  border-radius: 10px !important;
  font-weight: 600 !important;
  transition: all 0.3s ease !important;
}

.el-button--primary:hover {
  transform: translateY(-1px) !important;
  box-shadow: 0 4px 12px rgba(99, 102, 241, 0.25) !important;
}

.el-button {
  border-radius: 10px !important;
  font-weight: 500 !important;
  transition: all 0.3s ease !important;
}

.el-button:hover {
  transform: translateY(-1px) !important;
}

/* 隐藏Element Plus原始消息样式 */
.el-message {
  display: none !important;
}

/* 全局消息样式覆盖 */
:deep(.el-message) {
  display: none !important;
}
</style>
