<template>
  <div class="crawler-chart">
    <el-card header="实时爬取统计">
      <div class="chart-container">
        <!-- 关键词进度图表 -->
        <div class="progress-chart">
          <h4>关键词完成进度</h4>
          <div class="keyword-progress-list">
            <div 
              v-for="(item, index) in keywordProgress" 
              :key="item.keyword"
              class="keyword-item"
              :class="{ 'completed': item.completed, 'current': item.current }"
            >
              <div class="keyword-info">
                <span class="keyword-name">{{ item.keyword }}</span>
                <span class="keyword-count">{{ item.count || 0 }}个岗位</span>
              </div>
              <div class="keyword-status">
                <el-icon v-if="item.completed" class="success-icon"><Check /></el-icon>
                <el-icon v-else-if="item.current" class="loading-icon is-loading"><Loading /></el-icon>
                <el-icon v-else class="pending-icon"><Clock /></el-icon>
              </div>
            </div>
          </div>
        </div>

        <!-- 爬取速度图表 -->
        <div class="speed-chart" v-if="crawlerStore.isRunning">
          <h4>爬取速度</h4>
          <div class="speed-metrics">
            <div class="metric-item">
              <span class="metric-label">平均速度</span>
              <span class="metric-value">{{ averageSpeed }} 岗位/分钟</span>
            </div>
            <div class="metric-item">
              <span class="metric-label">当前速度</span>
              <span class="metric-value">{{ currentSpeed }} 岗位/分钟</span>
            </div>
          </div>
          
          <!-- 简单的速度趋势线 -->
          <div class="speed-trend">
            <div class="trend-line">
              <div 
                v-for="(point, index) in speedTrend" 
                :key="index"
                class="trend-point"
                :style="{ height: point + '%' }"
              ></div>
            </div>
          </div>
        </div>

        <!-- 岗位数量统计 -->
        <div class="jobs-stats">
          <h4>岗位发现统计</h4>
          <div class="stats-grid">
            <div class="stat-card">
              <div class="stat-number">{{ crawlerStore.jobsFound }}</div>
              <div class="stat-label">总岗位数</div>
            </div>
            <div class="stat-card">
              <div class="stat-number">{{ crawlerStore.keywordsCompleted }}</div>
              <div class="stat-label">已完成关键词</div>
            </div>
            <div class="stat-card">
              <div class="stat-number">{{ avgJobsPerKeyword }}</div>
              <div class="stat-label">平均岗位/关键词</div>
            </div>
            <div class="stat-card">
              <div class="stat-number">{{ completionRate }}%</div>
              <div class="stat-label">完成率</div>
            </div>
          </div>
        </div>

        <!-- 时间统计 -->
        <div class="time-stats" v-if="crawlerStore.taskStartTime">
          <h4>时间统计</h4>
          <div class="time-info">
            <div class="time-item">
              <span class="time-label">已用时间:</span>
              <span class="time-value">{{ formatElapsedTime() }}</span>
            </div>
            <div class="time-item" v-if="crawlerStore.estimatedTimeRemaining > 0">
              <span class="time-label">预计剩余:</span>
              <span class="time-value">{{ crawlerStore.formatDuration(crawlerStore.estimatedTimeRemaining) }}</span>
            </div>
            <div class="time-item">
              <span class="time-label">预计完成:</span>
              <span class="time-value">{{ estimatedFinishTime }}</span>
            </div>
          </div>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted, onUnmounted } from 'vue'
import { useCrawlerStore } from '../stores/crawler'

const crawlerStore = useCrawlerStore()

// 关键词进度数据
const keywordProgress = ref([])
const speedTrend = ref([])
const lastJobCount = ref(0)
const lastCheckTime = ref(Date.now())

// 计算属性
const averageSpeed = computed(() => {
  if (!crawlerStore.taskStartTime || crawlerStore.jobsFound === 0) return 0
  
  const elapsed = (Date.now() - crawlerStore.taskStartTime.getTime()) / 1000 / 60 // 分钟
  return Math.round(crawlerStore.jobsFound / elapsed)
})

const currentSpeed = computed(() => {
  // 这里可以计算最近一段时间的速度
  return averageSpeed.value // 简化实现
})

const avgJobsPerKeyword = computed(() => {
  if (crawlerStore.keywordsCompleted === 0) return 0
  return Math.round(crawlerStore.jobsFound / crawlerStore.keywordsCompleted)
})

const completionRate = computed(() => {
  if (crawlerStore.totalKeywords === 0) return 0
  return Math.round((crawlerStore.keywordsCompleted / crawlerStore.totalKeywords) * 100)
})

const estimatedFinishTime = computed(() => {
  if (!crawlerStore.estimatedTimeRemaining || !crawlerStore.taskStartTime) return '-'
  
  const finishTime = new Date(Date.now() + crawlerStore.estimatedTimeRemaining * 1000)
  return finishTime.toLocaleTimeString('zh-CN')
})

// 格式化运行时间
const formatElapsedTime = () => {
  if (!crawlerStore.taskStartTime) return '0秒'
  
  const now = new Date()
  const elapsed = Math.floor((now - crawlerStore.taskStartTime) / 1000)
  return crawlerStore.formatDuration(elapsed)
}

// 更新关键词进度
const updateKeywordProgress = () => {
  // 从爬虫store获取关键词列表（需要从配置或任务信息中获取）
  // 这里简化实现，实际应该从任务详情中获取
  const keywords = [] // 应该从当前任务配置中获取

  keywordProgress.value = keywords.map((keyword, index) => ({
    keyword,
    completed: index < crawlerStore.keywordsCompleted,
    current: index === crawlerStore.keywordsCompleted,
    count: 0 // 这里应该记录每个关键词找到的岗位数
  }))
}

// 更新速度趋势
const updateSpeedTrend = () => {
  const now = Date.now()
  const timeDiff = (now - lastCheckTime.value) / 1000 / 60 // 分钟
  const jobDiff = crawlerStore.jobsFound - lastJobCount.value
  
  if (timeDiff > 0) {
    const speed = jobDiff / timeDiff
    const normalizedSpeed = Math.min(100, Math.max(0, (speed / 50) * 100)) // 假设最大速度50岗位/分钟
    
    speedTrend.value.push(normalizedSpeed)
    
    // 只保留最近20个数据点
    if (speedTrend.value.length > 20) {
      speedTrend.value.shift()
    }
    
    lastJobCount.value = crawlerStore.jobsFound
    lastCheckTime.value = now
  }
}

// 定时更新
let updateInterval = null

onMounted(() => {
  updateKeywordProgress()
  
  // 每10秒更新一次趋势
  updateInterval = setInterval(() => {
    if (crawlerStore.isRunning) {
      updateSpeedTrend()
    }
  }, 10000)
})

onUnmounted(() => {
  if (updateInterval) {
    clearInterval(updateInterval)
  }
})

// 监听爬虫状态变化
watch(() => crawlerStore.keywordsCompleted, () => {
  updateKeywordProgress()
})

watch(() => crawlerStore.isRunning, (isRunning) => {
  if (isRunning) {
    lastJobCount.value = 0
    lastCheckTime.value = Date.now()
    speedTrend.value = []
  }
})
</script>

<style scoped>
.crawler-chart {
  height: 100%;
}

.chart-container {
  display: flex;
  flex-direction: column;
  gap: 20px;
  height: 100%;
}

.progress-chart h4,
.speed-chart h4,
.jobs-stats h4,
.time-stats h4 {
  margin: 0 0 15px 0;
  color: #303133;
  font-size: 16px;
  font-weight: 600;
}

/* 关键词进度 */
.keyword-progress-list {
  max-height: 200px;
  overflow-y: auto;
}

.keyword-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 12px;
  margin-bottom: 8px;
  border-radius: 12px;
  background-color: #f8fafc;
  border: 1px solid #e2e8f0;
  transition: all 0.3s ease;
}

.keyword-item.completed {
  background-color: #f0fdf4;
  border-color: #10b981;
}

.keyword-item.current {
  background-color: #fef3f2;
  border-color: #6366f1;
}

.keyword-info {
  display: flex;
  flex-direction: column;
  flex: 1;
}

.keyword-name {
  font-weight: 500;
  color: #303133;
}

.keyword-count {
  font-size: 12px;
  color: #666;
  margin-top: 2px;
}

.keyword-status {
  margin-left: 10px;
}

.success-icon {
  color: #10b981;
}

.loading-icon {
  color: #6366f1;
}

.pending-icon {
  color: #94a3b8;
}

/* 速度图表 */
.speed-metrics {
  display: flex;
  gap: 20px;
  margin-bottom: 15px;
}

.metric-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 10px;
  background-color: #f8fafc;
  border-radius: 12px;
  border: 1px solid #e2e8f0;
  flex: 1;
}

.metric-label {
  font-size: 12px;
  color: #666;
  margin-bottom: 5px;
}

.metric-value {
  font-size: 16px;
  font-weight: bold;
  color: #6366f1;
}

.speed-trend {
  height: 60px;
  background-color: #f8fafc;
  border-radius: 12px;
  border: 1px solid #e2e8f0;
  padding: 10px;
}

.trend-line {
  display: flex;
  align-items: end;
  height: 100%;
  gap: 2px;
}

.trend-point {
  flex: 1;
  background-color: #6366f1;
  border-radius: 2px;
  min-height: 2px;
  transition: height 0.3s ease;
}

/* 岗位统计 */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 15px;
}

.stat-card {
  text-align: center;
  padding: 15px;
  background-color: #f8fafc;
  border-radius: 12px;
  border: 1px solid #e2e8f0;
}

.stat-number {
  display: block;
  font-size: 24px;
  font-weight: bold;
  color: #6366f1;
  margin-bottom: 5px;
}

.stat-label {
  font-size: 12px;
  color: #64748b;
}

/* 时间统计 */
.time-info {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.time-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 12px;
  background-color: #f8fafc;
  border-radius: 12px;
  border: 1px solid #e2e8f0;
}

.time-label {
  font-size: 14px;
  color: #64748b;
}

.time-value {
  font-size: 14px;
  font-weight: 500;
  color: #1f2937;
}
</style>
