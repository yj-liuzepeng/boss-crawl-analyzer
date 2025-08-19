<template>
  <div class="home">
    <!-- 快速启动区域 -->
    <div class="quick-start-section">
      <div class="quick-start-header">
        <div class="header-info">
          <h2 class="section-title">
            <el-icon class="title-icon"><Lightning /></el-icon>
            快速启动爬虫
          </h2>
          <p class="section-desc">快速配置并启动Boss直聘岗位搜索</p>
        </div>
        <div class="status-badge">
          <el-tag 
            :type="crawlerStore.isRunning ? 'success' : 'info'" 
            size="large"
            class="status-tag"
          >
            <el-icon class="tag-icon" :class="{ 'loading-spin': crawlerStore.isRunning }">
              <Loading v-if="crawlerStore.isRunning" />
              <Check v-else />
            </el-icon>
            {{ crawlerStore.isRunning ? '运行中' : '就绪状态' }}
          </el-tag>
        </div>
      </div>
      
      <div class="quick-config-form">
        <el-row :gutter="24" class="config-row">
          <el-col :lg="6" :md="12" :sm="24">
            <div class="form-group">
              <label class="form-label">
                <el-icon><Location /></el-icon>
                目标城市
              </label>
              <el-select 
                v-model="quickForm.city" 
                placeholder="选择城市" 
                class="form-select"
                size="large"
              >
                <el-option
                  v-for="city in cities"
                  :key="city.key"
                  :label="city.name"
                  :value="city.key"
                />
              </el-select>
            </div>
          </el-col>
          
          <el-col :lg="8" :md="12" :sm="24">
            <div class="form-group">
              <label class="form-label">
                <el-icon><Search /></el-icon>
                搜索关键词
              </label>
              <el-input 
                v-model="quickKeywords" 
                placeholder="例如：前端开发,产品经理,UI设计" 
                class="form-input"
                size="large"
                @keyup.enter="startQuickCrawler"
              >
                <template #suffix>
                  <el-icon class="input-icon"><Edit /></el-icon>
                </template>
              </el-input>
            </div>
          </el-col>
          
          <el-col :lg="4" :md="12" :sm="24">
            <div class="form-group">
              <label class="form-label">
                <el-icon><Document /></el-icon>
                岗位数量
              </label>
              <el-input-number 
                v-model="quickForm.max_jobs" 
                :min="5" 
                :max="100" 
                class="form-number"
                size="large"
                controls-position="right"
              />
            </div>
          </el-col>
          
          <el-col :lg="6" :md="12" :sm="24">
            <div class="form-group action-group">
              <label class="form-label">&nbsp;</label>
              <el-button 
                type="primary" 
                size="large" 
                @click="startQuickCrawler"
                :disabled="!quickKeywords.trim() || crawlerStore.isRunning"
                class="start-button"
              >
                <el-icon class="button-icon" :class="{ 'loading-spin': crawlerStore.isRunning }">
                  <VideoPlay v-if="!crawlerStore.isRunning" />
                  <Loading v-else />
                </el-icon>
                {{ crawlerStore.isRunning ? '正在爬取...' : '立即开始' }}
              </el-button>
            </div>
          </el-col>
        </el-row>
      </div>
    </div>

    <!-- 实时监控区域 -->
    <div class="monitoring-section" v-if="crawlerStore.isRunning">
      <div class="monitoring-header">
        <div class="header-info">
          <h3 class="section-title">
            <el-icon class="title-icon"><Monitor /></el-icon>
            实时监控
          </h3>
          <p class="section-desc">爬虫运行状态和进度实时监控</p>
        </div>
        <el-button type="danger" size="small" @click="stopCrawler" class="stop-btn">
          <el-icon><VideoPause /></el-icon>
          停止爬虫
        </el-button>
      </div>
      
      <div class="monitoring-dashboard">
        <!-- 进度指标卡片 -->
        <div class="progress-indicators">
          <div class="progress-circle-card">
            <el-progress
              type="circle"
              :percentage="crawlerStore.progress"
              :width="70"
              :status="crawlerStore.progress === 100 ? 'success' : null"
              :stroke-width="5"
              class="main-progress"
            >
              <template #default="{ percentage }">
                <div class="progress-content">
                  <span class="percentage-value">{{ percentage }}%</span>
                </div>
              </template>
            </el-progress>
            <div class="progress-label">完成进度</div>
          </div>
          
          <div class="stats-container">
            <div class="stat-card" style="--card-accent: #6366f1;">
              <div class="stat-icon keywords">
                <el-icon><Key /></el-icon>
              </div>
              <div class="stat-info">
                <div class="stat-number">{{ crawlerStore.keywordsCompleted }}/{{ crawlerStore.totalKeywords }}</div>
                <div class="stat-label">关键词进度</div>
              </div>
            </div>
            
            <div class="stat-card" style="--card-accent: #10b981;">
              <div class="stat-icon jobs">
                <el-icon><Document /></el-icon>
              </div>
              <div class="stat-info">
                <div class="stat-number">{{ crawlerStore.jobsFound }}</div>
                <div class="stat-label">找到岗位</div>
              </div>
            </div>
            
            <div class="stat-card" style="--card-accent: #f59e0b;">
              <div class="stat-icon time">
                <el-icon><Timer /></el-icon>
              </div>
              <div class="stat-info">
                <div class="stat-number">{{ elapsedTimeDisplay }}</div>
                <div class="stat-label">已运行时间</div>
              </div>
            </div>
            
            <div class="stat-card" v-if="crawlerStore.estimatedTimeRemaining > 0" style="--card-accent: #ef4444;">
              <div class="stat-icon remaining">
                <el-icon><Clock /></el-icon>
              </div>
              <div class="stat-info">
                <div class="stat-number">{{ crawlerStore.formatDuration(crawlerStore.estimatedTimeRemaining) }}</div>
                <div class="stat-label">预计剩余</div>
              </div>
            </div>
          </div>
        </div>
        
        <!-- 当前状态信息 -->
        <div class="current-status-info">
          <div class="status-header">
            <el-icon class="status-icon" :class="{ 'is-loading': crawlerStore.isRunning, 'loading-spin': crawlerStore.isRunning }">
              <Loading v-if="crawlerStore.isRunning" />
              <Monitor v-else />
            </el-icon>
            <span class="status-text">{{ crawlerStore.message }}</span>
          </div>
          <div class="status-details">
            <div class="status-item">
              <span class="detail-label">当前关键词:</span>
              <el-tag type="primary" size="small" class="detail-value">
                {{ crawlerStore.currentKeyword || '准备中...' }}
              </el-tag>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 主要内容区域 -->
    <div class="main-content-section">
      <!-- 详细配置区域 -->
      <div class="config-section">
        <div class="section-header">
          <h3 class="section-title">
            <el-icon class="title-icon"><Setting /></el-icon>
            详细配置
          </h3>
          <p class="section-desc">自定义搜索参数和偏好设置</p>
        </div>
        
        <div class="config-content">
          <div class="config-form-wrapper">
            <el-form :model="form" class="config-form" @submit.prevent>
            <!-- 城市选择 -->
            <div class="form-section">
              <div class="form-group">
                <label class="form-label">
                  <el-icon><Location /></el-icon>
                  目标城市
                </label>
                <el-select v-model="form.city" placeholder="请选择城市" class="form-select">
                  <el-option
                    v-for="city in cities"
                    :key="city.key"
                    :label="city.name"
                    :value="city.key"
                  />
                </el-select>
              </div>
            </div>
            
            <!-- 关键词管理 -->
            <div class="form-section">
              <div class="form-group">
                <label class="form-label">
                  <el-icon><Search /></el-icon>
                  搜索关键词
                </label>
                <div class="keywords-manager">
                  <div class="keywords-display">
              <el-tag
                v-for="(keyword, index) in form.keywords"
                :key="index"
                closable
                @close="removeKeyword(index)"
                      class="keyword-tag"
                      size="large"
                      type="primary"
              >
                {{ keyword }}
              </el-tag>
              <el-input
                v-if="inputVisible"
                ref="inputRef"
                v-model="inputValue"
                size="small"
                      class="keyword-input"
                @keyup.enter="handleInputConfirm"
                @blur="handleInputConfirm"
                      placeholder="输入关键词"
                    />
                    <el-button 
                      v-else 
                      size="small" 
                      @click="showInput" 
                      type="primary" 
                      plain
                      class="add-keyword-btn"
                    >
                      <el-icon><Plus /></el-icon>
                      添加关键词
                    </el-button>
                  </div>
                  
                  <!-- 常用关键词 -->
                  <div class="common-keywords">
                    <div class="common-keywords-header">
                      <el-icon><Star /></el-icon>
                      <span>常用关键词</span>
                    </div>
                    <div class="common-keywords-list">
                      <el-button 
                        v-for="keyword in commonKeywords" 
                        :key="keyword"
                        size="small" 
                        plain
                        @click="addKeyword(keyword)"
                        :disabled="form.keywords.includes(keyword)"
                        class="common-keyword-btn"
                      >
                        {{ keyword }}
                      </el-button>
                    </div>
                  </div>
                </div>
              </div>
            </div>
            
            <!-- 岗位数量设置 -->
            <div class="form-section">
              <div class="form-group">
                <label class="form-label">
                  <el-icon><Document /></el-icon>
                  最大岗位数量
                </label>
                <div class="slider-container">
                  <el-slider
                    v-model="form.max_jobs"
                    :min="5"
                    :max="200"
                    :step="5"
                    show-stops
                    show-input
                    class="job-slider"
                  />
                  <div class="slider-tips">
                    <span class="tip-text">建议范围：20-50个岗位可获得较好的搜索效果</span>
                  </div>
                </div>
              </div>
            </div>
            
            <!-- 操作按钮 -->
            <div class="form-actions">
              <el-button type="primary" @click="saveConfig" :loading="saving" class="action-btn">
                <el-icon><Setting /></el-icon>
                保存配置
              </el-button>
              <el-button @click="resetForm" class="action-btn">
                <el-icon><Refresh /></el-icon>
                重置配置
              </el-button>
            <el-button
              type="success"
              @click="startCrawler"
                :disabled="form.keywords.length === 0 || crawlerStore.isRunning"
                class="action-btn start-crawler-btn"
            >
              <el-icon><VideoPlay /></el-icon>
              启动爬虫
            </el-button>
            </div>
          </el-form>
          </div>
        </div>
      </div>
      
      <!-- 日志区域 -->
      <div class="logs-section">
        <div class="section-header">
          <h3 class="section-title">
            <el-icon class="title-icon"><List /></el-icon>
            {{ crawlerStore.isRunning ? '实时日志' : '运行日志' }}
          </h3>
          <div class="header-actions">
            <el-button v-if="!crawlerStore.isRunning" size="small" @click="showRecentResults" type="primary">
              <el-icon><Document /></el-icon>
              查看结果
            </el-button>
            <el-button size="small" @click="crawlerStore.clearLogs" type="danger">
              <el-icon><Delete /></el-icon>
              清空日志
            </el-button>
            </div>
          </div>
          
        <div class="logs-content">
          <div class="log-container" ref="logContainer">
            <div
              v-for="log in crawlerStore.logs"
              :key="log.id"
              :class="['log-entry', `log-${log.type}`]"
            >
              <div class="log-timestamp">{{ log.timestamp }}</div>
              <div class="log-content">
                <el-icon class="log-icon">
                  <Check v-if="log.type === 'success'" />
                  <Warning v-else-if="log.type === 'warning'" />
                  <CircleClose v-else-if="log.type === 'error'" />
                  <InfoFilled v-else />
                </el-icon>
                <span class="log-text">{{ log.message }}</span>
              </div>
            </div>
            <div v-if="crawlerStore.logs.length === 0" class="no-logs">
              <el-icon class="empty-icon"><Document /></el-icon>
              <p>{{ crawlerStore.isRunning ? '等待日志输出...' : '暂无日志信息' }}</p>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 登录提示弹窗 -->
    <el-dialog
      v-model="loginDialog.visible"
      title="需要登录Boss直聘"
      width="500px"
      :close-on-click-modal="false"
      :close-on-press-escape="false"
      :show-close="false"
    >
      <div class="login-dialog-content">
        <div class="login-icon">
          <el-icon class="login-icon-symbol"><Setting /></el-icon>
        </div>
        
        <div class="login-message">
          <h3>请在浏览器中登录Boss直聘</h3>
          <p>系统已为您打开浏览器窗口，请按照以下步骤完成登录：</p>
        </div>
        
        <div class="login-steps">
          <div class="step-item">
            <div class="step-number">1</div>
            <div class="step-text">在弹出的浏览器窗口中，点击右上角的"登录"按钮</div>
          </div>
          <div class="step-item">
            <div class="step-number">2</div>
            <div class="step-text">使用手机号验证码或扫码方式登录</div>
          </div>
          <div class="step-item">
            <div class="step-number">3</div>
            <div class="step-text">登录成功后，爬虫将自动继续执行</div>
          </div>
        </div>
        
        <div class="login-status">
          <div class="status-indicator">
            <el-icon class="status-icon loading-spin"><Loading /></el-icon>
            <span class="status-text">{{ loginDialog.message }}</span>
          </div>
          
          <div class="remaining-time" v-if="loginDialog.remainingTime > 0">
            剩余时间: {{ Math.floor(loginDialog.remainingTime / 60) }}:{{ String(loginDialog.remainingTime % 60).padStart(2, '0') }}
          </div>
        </div>
      </div>
      
      <template #footer>
        <div class="login-dialog-footer">
          <el-button @click="cancelLogin" type="info">取消任务</el-button>
          <el-button type="primary" disabled>
            <el-icon class="loading-spin"><Loading /></el-icon>
            等待登录中...
          </el-button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onUnmounted, nextTick, watch } from 'vue'
import Message from '../services/message'
import { useRouter, useRoute } from 'vue-router'
import { useCrawlerStore } from '../stores/crawler'
import * as api from '../services/api'
// import CrawlerChart from '../components/CrawlerChart.vue'

const crawlerStore = useCrawlerStore()
const router = useRouter()
const route = useRoute()

// 实时更新定时器
let elapsedTimeTimer = null

// 实时运行时间显示
const elapsedTimeDisplay = ref('0秒')

// 表单数据
const form = reactive({
  city: 'shanghai',
  keywords: [],
  max_jobs: 20
})

// 快速配置
const quickForm = reactive({
  city: 'shanghai',
  max_jobs: 20
})

const quickKeywords = ref('')

// 城市列表
const cities = ref([])

// 关键词输入
const inputVisible = ref(false)
const inputValue = ref('')
const inputRef = ref()

// 加载状态
const saving = ref(false)

// 登录弹窗状态
const loginDialog = reactive({
  visible: false,
  message: '等待登录中...',
  remainingTime: 300 // 5分钟倒计时
})

// 常用关键词
const commonKeywords = ref([
  'Python开发',
  'Java开发', 
  '前端开发',
  '产品经理',
  '数据分析',
  'UI设计',
  '运营',
  '测试工程师',
  '算法工程师',
  '项目经理'
])

// 加载城市列表
const loadCities = async () => {
  try {
    cities.value = await api.getCities()
  } catch (error) {
    Message.error('加载城市列表失败')
  }
}

// 加载配置
const loadConfig = async () => {
  await crawlerStore.loadConfig()
  Object.assign(form, {
    city: crawlerStore.config.city,
    keywords: [...crawlerStore.config.keywords],
    max_jobs: crawlerStore.config.max_jobs
  })
}

// 保存配置
const saveConfig = async () => {
  if (form.keywords.length === 0) {
    Message.warning('请至少添加一个搜索关键词')
    return
  }
  
  saving.value = true
  try {
    await crawlerStore.updateConfig(form)
    Message.success('配置保存成功')
  } catch (error) {
    Message.error('配置保存失败')
  } finally {
    saving.value = false
  }
}

// 重置表单
const resetForm = () => {
  form.city = 'shanghai'
  form.keywords = []
  form.max_jobs = 20
}

// 快速启动爬虫
const startQuickCrawler = async () => {
  if (!quickKeywords.value.trim()) {
    Message.warning('请输入搜索关键词')
    return
  }
  
  const keywords = quickKeywords.value.split(',').map(k => k.trim()).filter(Boolean)
  
  if (keywords.length === 0) {
    Message.warning('请输入有效的关键词')
    return
  }
  
  try {
    const searchConfig = {
      city: quickForm.city,
      keywords: keywords,
      max_jobs: quickForm.max_jobs
    }
    
    await crawlerStore.startCrawler(searchConfig)
    Message.success(`已启动爬虫，搜索 ${keywords.length} 个关键词`)
    
    // 自动跳转到结果页面
    setTimeout(() => {
      if (crawlerStore.progress > 0) {
        // 可以选择跳转到任务管理页面查看进度
        // router.push('/tasks')
      }
    }, 1000)
  } catch (error) {
    Message.error('启动爬虫失败')
  }
}

// 添加关键词（通过快速按钮）
const addKeyword = (keyword) => {
  if (!form.keywords.includes(keyword)) {
    form.keywords.push(keyword)
  }
}

// 显示关键词输入框
const showInput = () => {
  inputVisible.value = true
  nextTick(() => {
    inputRef.value.focus()
  })
}

// 确认输入关键词
const handleInputConfirm = () => {
  if (inputValue.value && !form.keywords.includes(inputValue.value)) {
    form.keywords.push(inputValue.value)
  }
  inputVisible.value = false
  inputValue.value = ''
}

// 移除关键词
const removeKeyword = (index) => {
  form.keywords.splice(index, 1)
}

// 启动爬虫
const startCrawler = async () => {
  if (form.keywords.length === 0) {
    Message.warning('请至少添加一个搜索关键词')
    return
  }
  
  try {
    await crawlerStore.startCrawler(form)
    Message.success('爬虫启动成功')
  } catch (error) {
    Message.error('爬虫启动失败')
  }
}

// 停止爬虫
const stopCrawler = async () => {
  try {
    await crawlerStore.stopCrawler()
    Message.success('爬虫停止成功')
  } catch (error) {
    Message.error('爬虫停止失败')
  }
}

// 查看最近结果
const showRecentResults = async () => {
  try {
    router.push('/results')
  } catch (error) {
    Message.error('跳转失败')
  }
}

// 格式化运行时间
const formatElapsedTime = () => {
  if (!crawlerStore.taskStartTime) return '0秒'
  
  const now = new Date()
  const elapsed = Math.floor((now - crawlerStore.taskStartTime) / 1000)
  return crawlerStore.formatDuration(elapsed)
}

// 更新运行时间显示
const updateElapsedTime = () => {
  elapsedTimeDisplay.value = formatElapsedTime()
}

// 启动实时更新定时器
const startElapsedTimeTimer = () => {
  if (elapsedTimeTimer) {
    clearInterval(elapsedTimeTimer)
  }
  
  // 立即更新一次
  updateElapsedTime()
  
  elapsedTimeTimer = setInterval(() => {
    updateElapsedTime()
  }, 1000)
}

// 停止实时更新定时器
const stopElapsedTimeTimer = () => {
  if (elapsedTimeTimer) {
    clearInterval(elapsedTimeTimer)
    elapsedTimeTimer = null
  }
  // 停止时最后更新一次时间显示
  updateElapsedTime()
}

// 同步快速配置
const syncQuickForm = () => {
  quickForm.city = form.city
  quickForm.max_jobs = form.max_jobs
}

// 监听配置变化，同步到快速配置
watch(() => form.city, (newCity) => {
  quickForm.city = newCity
})

watch(() => form.max_jobs, (newMaxJobs) => {
  quickForm.max_jobs = newMaxJobs
})

// 监听爬虫运行状态，控制定时器
watch(() => crawlerStore.isRunning, (isRunning) => {
  if (isRunning) {
    startElapsedTimeTimer()
  } else {
    stopElapsedTimeTimer()
  }
})

// 处理从简历匹配跳转过来的关键词
const handleResumeMatchKeywords = () => {
  const { keywords, from } = route.query
  
  if (from === 'resume-match' && keywords) {
    // 设置快速启动的关键词
    quickKeywords.value = keywords
    
    // 同时更新详细配置中的关键词
    const keywordArray = keywords.split(',').map(k => k.trim()).filter(Boolean)
    form.keywords = keywordArray
    
    // 显示提示消息
    Message.success(`已自动匹配关键词：${keywords}`)
    
    // 清理URL参数，避免重复处理
    router.replace({ path: '/' })
  }
}

// 组件挂载
onMounted(() => {
  loadCities()
  loadConfig()
  syncQuickForm()
  
  // 处理简历匹配的关键词
  handleResumeMatchKeywords()
  
  // 如果已经在运行，启动定时器
  if (crawlerStore.isRunning) {
    startElapsedTimeTimer()
  }
})

// 取消登录
const cancelLogin = async () => {
  try {
    if (crawlerStore.currentTaskId) {
      await crawlerStore.stopCrawler()
    }
    loginDialog.visible = false
    loginDialog.remainingTime = 300
    Message.info('已取消爬虫任务')
  } catch (error) {
    Message.error('取消任务失败')
  }
}

// 监听爬虫store的WebSocket消息，处理登录相关消息
watch(() => crawlerStore.wsMessage, (message) => {
  if (!message) return
  
  switch (message.type) {
    case 'login_required':
      loginDialog.visible = true
      loginDialog.message = '请在浏览器中登录Boss直聘'
      loginDialog.remainingTime = 300
      break
      
    case 'login_waiting':
      if (loginDialog.visible) {
        loginDialog.message = message.message || '等待登录中...'
        loginDialog.remainingTime = message.remaining_time || 0
      }
      break
      
    case 'login_success':
      loginDialog.visible = false
      loginDialog.remainingTime = 300
      Message.success('登录成功，继续执行爬虫任务')
      break
      
    case 'browser_starting':
      // 可以在这里显示浏览器启动提示
      break
  }
})

// 组件卸载时清理定时器
onUnmounted(() => {
  stopElapsedTimeTimer()
})
</script>

<style scoped>
/* 主容器样式 */
.home {
  padding: 0;
  min-height: calc(100vh - 72px);
  background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
  position: relative;
}

.home::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
  opacity: 0.8;
  pointer-events: none;
}

/* 快速启动区域 */
.quick-start-section {
  background: linear-gradient(135deg, #e2d6ff 0%, #f2f2ff 100%);
  border-radius: 24px;
  padding: 32px;
  margin-bottom: 32px;
  color: #ffffff;
  box-shadow: 0 10px 20px rgba(99, 102, 241, 0.25);
  position: relative;
  overflow: hidden;
}

.quick-start-section::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(135deg, rgba(255, 255, 255, 0.1) 0%, rgba(255, 255, 255, 0.05) 100%);
  pointer-events: none;
}

.quick-start-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 24px;
}

.header-info {
  flex: 1;
}

.section-title {
  display: flex;
  align-items: center;
  gap: 12px;
  margin: 0 0 8px 0;
  font-size: 28px;
  font-weight: 700;
  color: #ffffff;
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.title-icon {
  font-size: 28px;
  color: #8e9eed;
}

.section-desc {
  margin: 0;
  font-size: 16px;
  color: rgba(255, 255, 255, 0.9);
  font-weight: 400;
}

.status-badge {
  flex-shrink: 0;
}

.status-tag {
  padding: 12px 20px;
  border-radius: 12px;
  font-weight: 600;
  font-size: 14px;
  border: none;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
  color: #5b21b6 !important;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.tag-icon {
  margin-right: 6px;
  font-size: 16px;
}

.quick-config-form {
  background: rgba(255, 255, 255, 0.15);
  border-radius: 16px;
  padding: 24px;
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.2);
  position: relative;
  z-index: 1;
}

.config-row {
  margin: 0;
}

.form-group {
  margin-bottom: 0;
}

.form-label {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
  font-size: 14px;
  font-weight: 600;
  color: rgba(255, 255, 255, 0.95);
}

.form-select,
.form-input,
.form-number {
  width: 100%;
}

.start-button {
  width: 100%;
  height: 48px;
  border-radius: 12px;
  font-weight: 600;
  font-size: 16px;
  background: linear-gradient(135deg, #ffffff 0%, #f7fafc 100%);
  border: none;
  color: #ffffff;
  transition: all 0.3s ease;
  box-shadow: 0 4px 15px rgba(255, 255, 255, 0.3);
}

.start-button:hover {
  background: linear-gradient(135deg, #f1f5f9 0%, #e2e8f0 100%);
  transform: translateY(-2px);
  box-shadow: 0 8px 20px rgba(255, 255, 255, 0.5);
  color: #5b21b6;
}

.button-icon {
  margin-right: 8px;
  font-size: 18px;
}

/* 实时监控区域 */
.monitoring-section {
  background: rgba(255, 255, 255, 0.95);
  border-radius: 24px;
  padding: 28px 36px;
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.3);
  margin-bottom: 32px;
  position: relative;
  overflow: hidden;
  backdrop-filter: blur(20px);
}

.monitoring-section::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 3px;
  background: linear-gradient(90deg, #ddceff 0%, #8b5cf6 50%, #6366f1 100%);
  border-radius: 24px 24px 0 0;
}

.monitoring-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.header-info h3 {
  margin: 0;
  font-size: 20px;
  font-weight: 700;
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.header-info p {
  margin: 4px 0 0 0;
  font-size: 14px;
  color: #64748b;
  font-weight: 500;
}

.monitoring-dashboard {
  display: flex;
  align-items: stretch;
  gap: 24px;
}

.progress-indicators {
  display: flex;
  gap: 16px;
  align-items: stretch;
  flex: 1;
}

.stats-container {
  display: flex;
  gap: 16px;
  flex: 1;
  align-items: stretch;
}

.progress-circle-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 16px;
  background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
  border-radius: 16px;
  border: 1px solid #e2e8f0;
  width: 120px;
  height: 150px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
  transition: all 0.3s ease;
  position: relative;
  overflow: hidden;
  flex-shrink: 0;
}

.progress-circle-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 2px;
  background: linear-gradient(90deg, #6366f1 0%, #8b5cf6 100%);
}

.progress-circle-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.1);
}

.progress-label {
  font-size: 13px;
  color: #475569;
  font-weight: 600;
  text-align: center;
  margin-top: 4px;
  letter-spacing: 0.25px;
}

.current-status-info {
  background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%);
  border-radius: 16px;
  padding: 20px 28px;
  border: 1px solid #bae6fd;
  width: 550px;
  height: 150px;
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
  justify-content: center;
  box-shadow: 0 4px 12px rgba(59, 130, 246, 0.1);
  transition: all 0.3s ease;
  position: relative;
  overflow: hidden;
}

.current-status-info::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 2px;
  background: linear-gradient(90deg, #3b82f6 0%, #06b6d4 100%);
}

.current-status-info:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 25px rgba(59, 130, 246, 0.15);
}

/* 主要内容区域 */
.main-content-section {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 32px;
  align-items: stretch;
}

/* 配置区域 */
.config-section {
  background: rgba(255, 255, 255, 0.9);
  border-radius: 24px;
  padding: 32px;
  backdrop-filter: blur(20px);
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.3);
  height: 700px;
  max-height: 700px;
  display: flex;
  flex-direction: column;
}

.section-header {
  margin-bottom: 24px;
  padding-bottom: 16px;
  border-bottom: 1px solid rgba(0, 0, 0, 0.06);
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-shrink: 0;
}

.config-content {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.config-form-wrapper {
  flex: 1;
  overflow-y: auto;
  padding-right: 8px;
  display: flex;
  flex-direction: column;
  position: relative;
}

.config-form-wrapper::after {
  content: '';
  position: sticky;
  bottom: 0;
  left: 0;
  right: 8px;
  height: 15px;
  background: linear-gradient(transparent, rgba(255, 255, 255, 0.95));
  pointer-events: none;
}

.config-form {
  flex: 1;
}

/* 隐藏局部滚动条但保持滚动功能 */
.config-form-wrapper,
.log-container {
  scrollbar-width: none; /* Firefox */
  -ms-overflow-style: none; /* IE 10+ */
}

.config-form-wrapper::-webkit-scrollbar,
.log-container::-webkit-scrollbar {
  width: 0; /* Chrome Safari */
}

.section-title {
  display: flex;
  align-items: center;
  gap: 12px;
  margin: 0;
  font-size: 20px;
  font-weight: 700;
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.section-desc {
  margin: 4px 0 0 0;
  font-size: 14px;
  color: #64748b;
  font-weight: 400;
}



.form-section {
  margin-bottom: 28px;
}

.form-section:last-child {
  margin-bottom: 0;
}

.form-group .form-label {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
  font-size: 14px;
  font-weight: 600;
  color: #4a5568;
}

.form-select {
  width: 100%;
}

/* 关键词管理器 */

.keywords-display {
  min-height: 80px;
  padding: 16px;
  border: 2px dashed #e5e7eb;
  border-radius: 12px;
  background: #f9fafb;
  margin-bottom: 16px;
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
}

.keyword-tag {
  margin: 0;
  border-radius: 8px;
  font-weight: 500;
  height: 32px;
  display: flex;
  align-items: center;
}

.keyword-input {
  max-width: 150px;
  height: 32px;
}

.add-keyword-btn {
  border-radius: 8px;
  border: 2px dashed #d1d5db;
  background: transparent;
  color: #ffffff;
  transition: all 0.3s ease;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0 16px;
}

.add-keyword-btn:hover {
  border-color: #6366f1;
  color: #6366f1;
  background: rgba(99, 102, 241, 0.05);
}

.common-keywords {
  background: #f8fafc;
  border-radius: 12px;
  padding: 16px;
  border: 1px solid #e2e8f0;
}

.common-keywords-header {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 12px;
  font-size: 13px;
  font-weight: 600;
  color: #475569;
}

.common-keywords-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.common-keyword-btn {
  border-radius: 6px;
  font-size: 12px;
  padding: 4px 12px;
  border: 1px solid #e2e8f0;
  transition: all 0.3s ease;
}

.common-keyword-btn:hover:not(:disabled) {
  border-color: #6366f1;
  color: #6366f1;
  background: rgba(99, 102, 241, 0.05);
}

/* 滑块容器 */

.job-slider {
  margin-bottom: 12px;
}

.slider-tips {
  margin-top: 8px;
}

.tip-text {
  font-size: 12px;
  color: #64748b;
  font-style: italic;
}

/* 操作按钮 */
.form-actions {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
  padding: 16px 0 0 0;
  border-top: 1px solid rgba(0, 0, 0, 0.06);
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
  flex-shrink: 0;
  margin-top: auto;
}

.action-btn {
  border-radius: 10px;
  font-weight: 600;
  padding: 12px 20px;
  transition: all 0.3s ease;
}

.start-crawler-btn {
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
  border: none;
  color: white;
}

.start-crawler-btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(99, 102, 241, 0.4);
}

/* 停止按钮样式 */
.stop-btn {
  border-radius: 8px;
  font-weight: 600;
}

/* 进度内容样式 */
.progress-content {
  text-align: center;
}

.percentage-value {
  display: block;
  font-size: 14px;
  font-weight: 700;
  color: #1f2937;
}

.stat-card {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 20px;
  background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
  border-radius: 16px;
  border: 1px solid #e2e8f0;
  transition: all 0.3s ease;
  flex: 1;
  min-width: 150px;
  height: 150px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
  position: relative;
  overflow: hidden;
}

.stat-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 2px;
  background: var(--card-accent, #6366f1);
}

.stat-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.1);
  border-color: #cbd5e1;
}

.stat-icon {
  width: 40px;
  height: 40px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 16px;
  flex-shrink: 0;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  transition: all 0.3s ease;
}

.stat-icon.keywords {
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
}

.stat-icon.jobs {
  background: linear-gradient(135deg, #10b981 0%, #059669 100%);
}

.stat-icon.time {
  background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
}

.stat-icon.remaining {
  background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
}

.stat-info {
  flex: 1;
}

.stat-number {
  display: block;
  font-size: 18px;
  font-weight: 700;
  color: #0f172a;
  margin-bottom: 2px;
  line-height: 1.2;
  letter-spacing: -0.025em;
}

.stat-label {
  font-size: 12px;
  color: #64748b;
  font-weight: 600;
  line-height: 1.2;
  letter-spacing: 0.25px;
}

.current-status-card {
  background: linear-gradient(135deg, #eff6ff 0%, #dbeafe 100%);
  border-radius: 12px;
  padding: 20px;
  border: 1px solid #bfdbfe;
}

.status-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 12px;
}

.status-icon {
  color: #2563eb;
  font-size: 18px;
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.6; }
}

/* Loading旋转动画 */
@keyframes loading-spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.loading-spin {
  animation: loading-spin 1s linear infinite;
}

.status-text {
  font-size: 15px;
  font-weight: 700;
  color: #1e3a8a;
  line-height: 1.3;
  flex: 1;
  letter-spacing: -0.025em;
}

.status-details {
  display: flex;
  gap: 20px;
  flex-wrap: wrap;
  align-items: center;
  justify-content: flex-start;
}

.status-item {
  display: flex;
  align-items: center;
  gap: 6px;
}

.detail-label {
  font-size: 13px;
  color: #64748b;
  font-weight: 600;
  letter-spacing: 0.25px;
}

.detail-value {
  font-size: 13px;
  color: #0f172a;
  font-weight: 700;
  letter-spacing: -0.025em;
}

/* 日志区域 */
.logs-section {
  background: rgba(255, 255, 255, 0.9);
  border-radius: 24px;
  padding: 32px;
  backdrop-filter: blur(20px);
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.3);
  height: 700px;
  max-height: 700px;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.header-actions {
  display: flex;
  gap: 8px;
}



.logs-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-height: 0;
  overflow: hidden;
}

.log-container {
  height: 600px;
  max-height: 600px;
  overflow-y: auto;
  background: #f8fafc;
  border-radius: 12px;
  padding: 16px;
  border: 1px solid #e2e8f0;
  position: relative;
}

.log-container::after {
  content: '';
  position: sticky;
  bottom: 0;
  left: 0;
  right: 0;
  height: 20px;
  background: linear-gradient(transparent, #f8fafc);
  pointer-events: none;
  border-radius: 0 0 12px 12px;
}

.log-entry {
  display: flex;
  gap: 10px;
  margin-bottom: 8px;
  padding: 8px 12px;
  background: white;
  border-radius: 6px;
  border: 1px solid #f3f4f6;
  transition: all 0.2s ease;
}

.log-entry:hover {
  border-color: #e5e7eb;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.06);
}

.log-timestamp {
  font-size: 10px;
  color: #9ca3af;
  font-weight: 500;
  min-width: 50px;
  font-family: 'SF Mono', 'Monaco', 'Inconsolata', 'Roboto Mono', monospace;
  flex-shrink: 0;
}

.log-content {
  display: flex;
  align-items: flex-start;
  gap: 6px;
  flex: 1;
}

.log-icon {
  margin-top: 1px;
  font-size: 12px;
  flex-shrink: 0;
}

.log-text {
  font-size: 12px;
  line-height: 1.4;
  color: #374151;
}

.log-success .log-icon {
  color: #10b981;
}

.log-error .log-icon {
  color: #ef4444;
}

.log-warning .log-icon {
  color: #f59e0b;
}

.log-info .log-icon {
  color: #3b82f6;
}

.no-logs {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 200px;
  color: #9ca3af;
}

.empty-icon {
  font-size: 48px;
  margin-bottom: 12px;
  opacity: 0.5;
}

.no-logs p {
  margin: 0;
  font-size: 14px;
  font-weight: 500;
}

/* 响应式设计 */
@media (max-width: 1200px) {
  .main-content-section {
    grid-template-columns: 1fr;
    gap: 24px;
  }
  
  .progress-indicators {
    justify-content: center;
    gap: 16px;
  }
}

@media (max-width: 768px) {
  .quick-start-section {
    padding: 24px;
    margin-bottom: 24px;
  }
  
  .quick-start-header {
    flex-direction: column;
    gap: 16px;
    align-items: flex-start;
  }
  
  .section-title {
    font-size: 24px;
  }
  
  .config-section,
  .monitoring-section,
  .logs-section {
    padding: 24px;
  }
  
  .monitoring-header {
    flex-direction: column;
    gap: 12px;
    align-items: flex-start;
  }
  
  .monitoring-dashboard {
    flex-direction: column;
    gap: 20px;
  }
  
  .progress-indicators {
    flex-wrap: wrap;
    justify-content: center;
    gap: 16px;
  }
  
  .stats-container {
    flex-wrap: wrap;
    justify-content: center;
    gap: 16px;
  }
  
  .progress-circle-card {
    min-width: auto;
    width: 110px;
    height: 130px;
  }
  
  .stat-card {
    min-width: 140px;
    width: 140px;
    height: 130px;
    flex: none;
  }

  .current-status-info {
    min-width: auto;
    width: 100%;
    height: 130px;
  }
  
  .config-section,
  .logs-section {
    height: 500px;
    max-height: 500px;
  }
  
  .log-container {
    height: 350px;
    max-height: 350px;
  }
  
  .form-actions {
    flex-direction: column;
  }
  
  .action-btn {
    width: 100%;
  }
  
  .status-details {
    flex-direction: column;
    gap: 12px;
  }
}

@media (max-width: 480px) {
  .config-row {
    margin: 0;
  }
  
  .config-row .el-col {
    margin-bottom: 20px;
  }
  
  .config-row .el-col:last-child {
    margin-bottom: 0;
  }
}

/* 登录弹窗样式 */
.login-dialog-content {
  text-align: center;
  padding: 20px 0;
}

.login-icon {
  margin-bottom: 24px;
}

.login-icon-symbol {
  font-size: 64px;
  color: #6366f1;
  background: linear-gradient(135deg, #e0e7ff 0%, #f0f4ff 100%);
  padding: 20px;
  border-radius: 50%;
  box-shadow: 0 8px 24px rgba(99, 102, 241, 0.2);
}

.login-message {
  margin-bottom: 32px;
}

.login-message h3 {
  margin: 0 0 12px 0;
  font-size: 20px;
  font-weight: 700;
  color: #1f2937;
}

.login-message p {
  margin: 0;
  font-size: 14px;
  color: #6b7280;
  line-height: 1.5;
}

.login-steps {
  text-align: left;
  margin-bottom: 32px;
}

.step-item {
  display: flex;
  align-items: flex-start;
  gap: 16px;
  margin-bottom: 16px;
  padding: 16px;
  background: #f8fafc;
  border-radius: 12px;
  border-left: 4px solid #6366f1;
}

.step-item:last-child {
  margin-bottom: 0;
}

.step-number {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 24px;
  height: 24px;
  background: #6366f1;
  color: white;
  border-radius: 50%;
  font-size: 12px;
  font-weight: 700;
  flex-shrink: 0;
}

.step-text {
  font-size: 14px;
  color: #374151;
  line-height: 1.5;
  flex: 1;
}

.login-status {
  background: #eff6ff;
  border-radius: 12px;
  padding: 20px;
  border: 1px solid #bfdbfe;
  margin-bottom: 16px;
}

.status-indicator {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  margin-bottom: 12px;
}

.status-icon {
  color: #3b82f6;
  font-size: 18px;
}

.status-text {
  font-size: 16px;
  font-weight: 600;
  color: #1e40af;
}

.remaining-time {
  font-size: 14px;
  color: #6b7280;
  font-weight: 500;
  text-align: center;
}

.login-dialog-footer {
  display: flex;
  justify-content: center;
  gap: 12px;
}
</style>
