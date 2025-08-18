import { defineStore } from 'pinia'
import { ref, reactive } from 'vue'
import * as api from '../services/api'

export const useCrawlerStore = defineStore('crawler', () => {
  // 状态
  const isRunning = ref(false)
  const currentTask = ref(null)
  const progress = ref(0)
  const message = ref('')
  const logs = ref([])
  const results = ref([])
  const tasks = ref([])  // 所有任务列表
  const currentTaskDetail = ref(null)  // 当前任务详情
  const config = reactive({
    city: 'shanghai',
    city_name: '上海',
    keywords: [],
    max_jobs: 20
  })
  
  // 新增状态
  const currentKeyword = ref('')
  const keywordsCompleted = ref(0)
  const totalKeywords = ref(0)
  const jobsFound = ref(0)
  const estimatedTimeRemaining = ref(0)
  const taskStartTime = ref(null)
  const taskDuration = ref(0)
  const wsMessage = ref(null)  // 当前WebSocket消息
  const currentTaskId = ref(null)  // 当前任务ID

  // WebSocket连接
  let ws = null

  // 初始化WebSocket
  const initWebSocket = () => {
    const wsUrl = `ws://127.0.0.1:8000/ws`
    ws = new WebSocket(wsUrl)

    ws.onopen = () => {
      console.log('WebSocket连接已建立')
      addLog('WebSocket连接已建立', 'success')
    }

    ws.onmessage = (event) => {
      const data = JSON.parse(event.data)
      handleWebSocketMessage(data)
    }

    ws.onclose = () => {
      console.log('WebSocket连接已关闭')
      addLog('WebSocket连接已关闭', 'warning')
      // 5秒后重连
      setTimeout(() => {
        if (!ws || ws.readyState === WebSocket.CLOSED) {
          initWebSocket()
        }
      }, 5000)
    }

    ws.onerror = (error) => {
      console.error('WebSocket错误:', error)
      addLog('WebSocket连接错误', 'error')
    }
  }

  // 处理WebSocket消息
  const handleWebSocketMessage = (data) => {
    console.log('收到WebSocket消息:', data)
    
    // 更新wsMessage供组件监听
    wsMessage.value = data
    
    switch (data.type) {
      case 'crawler_started':
        isRunning.value = true
        currentTask.value = data.task_id
        currentTaskId.value = data.task_id
        progress.value = 0
        message.value = data.message
        taskStartTime.value = new Date()
        currentKeyword.value = ''
        keywordsCompleted.value = 0
        totalKeywords.value = 0
        jobsFound.value = 0
        estimatedTimeRemaining.value = 0
        addLog(data.message, 'info')
        break
        
      case 'crawler_progress':
        progress.value = data.progress || 0
        message.value = data.message
        currentKeyword.value = data.current_keyword || ''
        keywordsCompleted.value = data.keywords_completed || 0
        totalKeywords.value = data.total_keywords || 0
        jobsFound.value = data.jobs_found || 0
        estimatedTimeRemaining.value = data.estimated_time_remaining || 0
        addLog(data.message, 'info')
        break
        
      case 'keyword_completed':
        keywordsCompleted.value = data.keywords_completed || keywordsCompleted.value + 1
        jobsFound.value = data.total_jobs_found || jobsFound.value
        addLog(`${data.message} (耗时 ${data.duration?.toFixed(1) || '未知'}秒)`, 'success')
        break
        
      case 'keyword_failed':
        addLog(`${data.message}`, 'error')
        break
        
      case 'crawler_completed':
        isRunning.value = false
        currentTask.value = null
        currentTaskId.value = null
        progress.value = 100
        message.value = data.message
        jobsFound.value = data.total_jobs || 0
        estimatedTimeRemaining.value = 0
        taskDuration.value = data.duration || 0
        addLog(`${data.message} (总耗时 ${data.duration?.toFixed(1) || '未知'}秒)`, 'success')
        // 刷新结果列表和任务列表
        loadResults()
        loadTasks()
        break
        
      case 'crawler_error':
        isRunning.value = false
        currentTask.value = null
        currentTaskId.value = null
        message.value = data.message
        estimatedTimeRemaining.value = 0
        addLog(data.message, 'error')
        loadTasks()
        break
        
      case 'crawler_cancelled':
      case 'crawler_stopped':
        isRunning.value = false
        currentTask.value = null
        currentTaskId.value = null
        message.value = data.message
        estimatedTimeRemaining.value = 0
        addLog(data.message, 'warning')
        loadTasks()
        break
        
      // 登录相关消息处理
      case 'login_required':
      case 'login_waiting':
      case 'login_success':
      case 'browser_starting':
        // 这些消息主要由组件监听wsMessage处理
        addLog(data.message, data.type === 'login_success' ? 'success' : 'info')
        break
    }
  }

  // 添加日志
  const addLog = (msg, type = 'info') => {
    logs.value.unshift({
      id: Date.now(),
      message: msg,
      type,
      timestamp: new Date().toLocaleString()
    })
    // 保持最多100条日志
    if (logs.value.length > 100) {
      logs.value = logs.value.slice(0, 100)
    }
  }

  // 加载配置
  const loadConfig = async () => {
    try {
      const data = await api.getConfig()
      Object.assign(config, data)
    } catch (error) {
      console.error('加载配置失败:', error)
      addLog('加载配置失败', 'error')
    }
  }

  // 更新配置
  const updateConfig = async (newConfig) => {
    try {
      await api.updateConfig(newConfig)
      Object.assign(config, newConfig)
      addLog('配置更新成功', 'success')
    } catch (error) {
      console.error('更新配置失败:', error)
      addLog('更新配置失败', 'error')
      throw error
    }
  }

  // 启动爬虫
  const startCrawler = async (searchConfig) => {
    try {
      const result = await api.startCrawler(searchConfig)
      addLog('爬虫启动请求已发送', 'info')
      return result
    } catch (error) {
      console.error('启动爬虫失败:', error)
      addLog('启动爬虫失败', 'error')
      throw error
    }
  }

  // 停止爬虫
  const stopCrawler = async () => {
    if (!currentTask.value) return
    
    try {
      await api.stopCrawler(currentTask.value)
      addLog('爬虫停止请求已发送', 'info')
    } catch (error) {
      console.error('停止爬虫失败:', error)
      addLog('停止爬虫失败', 'error')
      throw error
    }
  }

  // 加载结果列表
  const loadResults = async () => {
    try {
      results.value = await api.getResults()
    } catch (error) {
      console.error('加载结果失败:', error)
      addLog('加载结果失败', 'error')
    }
  }

  // 加载任务列表
  const loadTasks = async () => {
    try {
      tasks.value = await api.getAllTasks()
    } catch (error) {
      console.error('加载任务列表失败:', error)
      addLog('加载任务列表失败', 'error')
    }
  }

  // 加载任务详情
  const loadTaskDetail = async (taskId) => {
    try {
      const detail = await api.getTaskDetail(taskId)
      currentTaskDetail.value = detail
      return detail
    } catch (error) {
      console.error('加载任务详情失败:', error)
      addLog('加载任务详情失败', 'error')
      throw error
    }
  }

  // 删除结果文件
  const deleteResultFile = async (filename) => {
    try {
      await api.deleteResultFile(filename)
      addLog('文件删除成功', 'success')
      await loadResults() // 刷新结果列表
    } catch (error) {
      console.error('删除文件失败:', error)
      addLog('删除文件失败', 'error')
      throw error
    }
  }

  // 格式化时间
  const formatDuration = (seconds) => {
    if (!seconds) return '0秒'
    
    const hours = Math.floor(seconds / 3600)
    const minutes = Math.floor((seconds % 3600) / 60)
    const secs = Math.floor(seconds % 60)
    
    if (hours > 0) {
      return `${hours}小时${minutes}分${secs}秒`
    } else if (minutes > 0) {
      return `${minutes}分${secs}秒`
    } else {
      return `${secs}秒`
    }
  }

  // 清空日志
  const clearLogs = () => {
    logs.value = []
  }

  return {
    // 基础状态
    isRunning,
    currentTask,
    progress,
    message,
    logs,
    results,
    config,
    
    // 新增状态
    tasks,
    currentTaskDetail,
    currentKeyword,
    keywordsCompleted,
    totalKeywords,
    jobsFound,
    estimatedTimeRemaining,
    taskStartTime,
    taskDuration,
    wsMessage,
    currentTaskId,
    
    // 方法
    initWebSocket,
    loadConfig,
    updateConfig,
    startCrawler,
    stopCrawler,
    loadResults,
    loadTasks,
    loadTaskDetail,
    deleteResultFile,
    clearLogs,
    addLog,
    formatDuration
  }
})
