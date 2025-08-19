<template>
  <div class="tasks-modern">
    <el-card header="任务管理">
      <template #header>
        <div style="display: flex; justify-content: space-between; align-items: center;">
          <span>任务管理</span>
          <el-button size="small" @click="loadTasks">刷新</el-button>
        </div>
      </template>
      
      <!-- 任务统计 -->
      <div class="task-stats" style="margin-bottom: 20px;">
        <el-row :gutter="20">
          <el-col :span="6">
            <el-statistic title="总任务数" :value="tasks.length" />
          </el-col>
          <el-col :span="6">
            <el-statistic title="运行中" :value="runningTasks" />
          </el-col>
          <el-col :span="6">
            <el-statistic title="已完成" :value="completedTasks" />
          </el-col>
          <el-col :span="6">
            <el-statistic title="失败" :value="failedTasks" />
          </el-col>
        </el-row>
      </div>

      <!-- 任务列表 -->
      <el-table 
        :data="tasks" 
        style="width: 100%" 
        @row-click="showTaskDetail"
        :empty-text="''"
      >
        <el-table-column label="状态" min-width="100">
          <template #default="{ row }">
            <el-tag
              :type="getStatusType(row.status)"
              size="small"
            >
              {{ getStatusText(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="task_id" label="任务ID" min-width="200" show-overflow-tooltip>
          <template #default="{ row }">
            <span style="font-family: monospace; font-size: 12px;">{{ row.task_id }}...</span>
          </template>
        </el-table-column>
        <el-table-column label="关键词" min-width="200">
          <template #default="{ row }">
            <el-tag 
              v-for="keyword in row.request?.keywords?.slice(0, 3)" 
              :key="keyword"
              size="small"
              style="margin-right: 5px;"
            >
              {{ keyword }}
            </el-tag>
            <span v-if="row.request?.keywords?.length > 3" style="color: #999; font-size: 12px;">
              +{{ row.request.keywords.length - 3 }}
            </span>
          </template>
        </el-table-column>
        <el-table-column label="城市" min-width="100">
          <template #default="{ row }">
            {{ getCityName(row.request?.city) }}
          </template>
        </el-table-column>
        <el-table-column label="进度" min-width="120">
          <template #default="{ row }">
            <el-progress
              :percentage="row.progress"
              :status="row.status === 'completed' ? 'success' : (row.status === 'error' ? 'exception' : null)"
              style="width: 100px;"
            />
          </template>
        </el-table-column>
        <el-table-column label="岗位数" min-width="80">
          <template #default="{ row }">
            {{ row.jobs_found || 0 }}
          </template>
        </el-table-column>
        <el-table-column label="开始时间" min-width="180">
          <template #default="{ row }">
            {{ formatDate(row.start_time) }}
          </template>
        </el-table-column>
        <el-table-column label="耗时" min-width="100">
          <template #default="{ row }">
            {{ formatDuration(row) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150">
          <template #default="{ row }">
            <el-button size="small" @click.stop="showTaskDetail(row)">详情</el-button>
            <el-button 
              v-if="row.status === 'running'" 
              size="small" 
              type="danger" 
              @click.stop="stopTask(row.task_id)"
            >
              停止
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-empty v-if="tasks.length === 0" description="暂无任务记录" />
    </el-card>

    <!-- 任务详情弹窗 -->
    <el-dialog
      v-model="detailVisible"
      title="任务详情"
      width="80%"
      top="5vh"
    >
      <div v-if="selectedTask" class="task-detail">
        <!-- 基本信息 -->
        <el-descriptions :column="2" border style="margin-bottom: 20px;">
          <el-descriptions-item label="任务ID">
            <span style="font-family: monospace; font-size: 12px;">{{ selectedTask.task_id }}</span>
          </el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :type="getStatusType(selectedTask.status)">
              {{ getStatusText(selectedTask.status) }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="开始时间">{{ formatDate(selectedTask.start_time) }}</el-descriptions-item>
          <el-descriptions-item label="结束时间">{{ formatDate(selectedTask.end_time) }}</el-descriptions-item>
          <el-descriptions-item label="进度">{{ selectedTask.progress }}%</el-descriptions-item>
          <el-descriptions-item label="耗时">{{ formatDuration(selectedTask) }}</el-descriptions-item>
          <el-descriptions-item label="当前关键词">{{ selectedTask.current_keyword || '-' }}</el-descriptions-item>
          <el-descriptions-item label="关键词进度">{{ selectedTask.keywords_completed }}/{{ selectedTask.total_keywords }}</el-descriptions-item>
          <el-descriptions-item label="找到岗位">{{ selectedTask.jobs_found || 0 }} 个</el-descriptions-item>
          <el-descriptions-item label="预计剩余">
            {{ selectedTask.estimated_time_remaining ? crawlerStore.formatDuration(selectedTask.estimated_time_remaining) : '-' }}
          </el-descriptions-item>
        </el-descriptions>

        <!-- 搜索配置 -->
        <div style="margin-bottom: 20px;">
          <h4>搜索配置</h4>
          <el-descriptions :column="2" border>
            <el-descriptions-item label="城市">{{ getCityName(selectedTask.request?.city) }}</el-descriptions-item>
            <el-descriptions-item label="最大岗位数">{{ selectedTask.request?.max_jobs || 20 }}</el-descriptions-item>
            <el-descriptions-item label="关键词" :span="2">
              <el-tag 
                v-for="keyword in selectedTask.request?.keywords || []" 
                :key="keyword"
                style="margin-right: 8px; margin-bottom: 5px;"
              >
                {{ keyword }}
              </el-tag>
            </el-descriptions-item>
          </el-descriptions>
        </div>

        <!-- 执行日志 -->
        <div v-if="taskDetail?.logs && taskDetail.logs.length > 0">
          <h4>执行日志</h4>
          <div class="task-logs">
            <div
              v-for="log in taskDetail.logs"
              :key="log.timestamp"
              :class="['log-item', `log-${log.level}`]"
            >
              <span class="log-time">{{ formatLogTime(log.timestamp) }}</span>
              <span class="log-level">{{ log.level.toUpperCase() }}</span>
              <span class="log-message">{{ log.message }}</span>
            </div>
          </div>
        </div>
      </div>

      <template #footer>
        <el-button @click="detailVisible = false">关闭</el-button>
        <el-button 
          v-if="selectedTask?.status === 'running'" 
          type="danger" 
          @click="stopTask(selectedTask.task_id)"
        >
          停止任务
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessageBox } from 'element-plus'
import Message from '../services/message'
import { useCrawlerStore } from '../stores/crawler'
import * as api from '../services/api'

const crawlerStore = useCrawlerStore()

// 数据
const tasks = ref([])
const detailVisible = ref(false)
const selectedTask = ref(null)
const taskDetail = ref(null)

// 计算属性
const runningTasks = computed(() => {
  return tasks.value.filter(task => task.status === 'running').length
})

const completedTasks = computed(() => {
  return tasks.value.filter(task => task.status === 'completed').length
})

const failedTasks = computed(() => {
  return tasks.value.filter(task => task.status === 'error').length
})

// 加载任务列表
const loadTasks = async () => {
  try {
    tasks.value = await api.getAllTasks()
  } catch (error) {
    console.error('加载任务列表失败:', error)
    Message.error('加载任务列表失败')
  }
}

// 显示任务详情
const showTaskDetail = async (task) => {
  try {
    selectedTask.value = task
    taskDetail.value = await api.getTaskDetail(task.task_id)
    detailVisible.value = true
  } catch (error) {
    console.error('加载任务详情失败:', error)
    Message.error('加载任务详情失败')
  }
}

// 停止任务
const stopTask = async (taskId) => {
  try {
    await ElMessageBox.confirm(
      '确定要停止此任务吗？',
      '确认停止',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning',
      }
    )
    
    await api.stopCrawler(taskId)
    Message.success('任务停止成功')
    detailVisible.value = false
    await loadTasks()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('停止任务失败:', error)
      Message.error('停止任务失败')
    }
  }
}

// 获取状态类型
const getStatusType = (status) => {
  const types = {
    'running': 'primary',
    'completed': 'success',
    'error': 'danger',
    'cancelled': 'warning',
    'stopped': 'info'
  }
  return types[status] || 'info'
}

// 获取状态文本
const getStatusText = (status) => {
  const texts = {
    'running': '运行中',
    'completed': '已完成',
    'error': '失败',
    'cancelled': '已取消',
    'stopped': '已停止'
  }
  return texts[status] || status
}

// 获取城市名称
const getCityName = (cityKey) => {
  // 这里可以从配置或API获取城市名称映射
  const cityNames = {
    'shanghai': '上海',
    'beijing': '北京',
    'guangzhou': '广州',
    'shenzhen': '深圳',
    'hangzhou': '杭州'
  }
  return cityNames[cityKey] || cityKey || '-'
}

// 格式化时间
const formatDate = (dateString) => {
  if (!dateString) return '-'
  return new Date(dateString).toLocaleString('zh-CN')
}

// 格式化日志时间
const formatLogTime = (timestamp) => {
  if (!timestamp) return ''
  return new Date(timestamp).toLocaleTimeString('zh-CN')
}

// 格式化持续时间
const formatDuration = (task) => {
  if (!task.start_time) return '-'
  
  const start = new Date(task.start_time)
  const end = task.end_time ? new Date(task.end_time) : new Date()
  const duration = Math.floor((end - start) / 1000)
  
  return crawlerStore.formatDuration(duration)
}

// 组件挂载
onMounted(() => {
  loadTasks()
})
</script>

<style scoped>
.task-stats {
  background-color: #f8fafc;
  padding: 20px;
  border-radius: 12px;
  border: 1px solid #e2e8f0;
}

.task-detail {
  max-height: 600px;
  overflow-y: auto;
  scrollbar-width: none; /* Firefox */
  -ms-overflow-style: none; /* IE 10+ */
}

.task-detail::-webkit-scrollbar {
  width: 0; /* Chrome Safari */
}

.task-logs {
  max-height: 300px;
  overflow-y: auto;
  scrollbar-width: none; /* Firefox */
  -ms-overflow-style: none; /* IE 10+ */
  background-color: #f8fafc;
  padding: 15px;
  border-radius: 12px;
  border: 1px solid #e2e8f0;
  font-family: 'Courier New', monospace;
  font-size: 12px;
}

.task-logs::-webkit-scrollbar {
  width: 0; /* Chrome Safari */
}

.log-item {
  display: flex;
  margin-bottom: 5px;
  line-height: 1.4;
}

.log-time {
  color: #999;
  margin-right: 10px;
  white-space: nowrap;
  width: 80px;
}

.log-level {
  margin-right: 10px;
  white-space: nowrap;
  width: 50px;
  font-weight: bold;
}

.log-message {
  flex: 1;
}

.log-success .log-level {
  color: #67c23a;
}

.log-error .log-level {
  color: #f56c6c;
}

.log-warning .log-level {
  color: #e6a23c;
}

.log-info .log-level {
  color: #409eff;
}

.el-table {
  cursor: pointer;
}

.el-table tbody tr:hover {
  background-color: #f8fafc;
}

/* 现代化样式增强 */
.tasks-modern {
  padding: 0;
}

/* 表格样式优化 */
:deep(.el-table) {
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
}

:deep(.el-table th) {
  background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
  color: #374151;
  font-weight: 600;
}

:deep(.el-table tr:hover > td) {
  background: #f8fafc;
}

/* 任务详情样式 */
.task-logs {
  background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
  border: 1px solid rgba(0, 0, 0, 0.05);
  border-radius: 12px;
}

/* 描述列表样式 */
:deep(.el-descriptions__table) {
  border-radius: 8px;
  overflow: hidden;
}

:deep(.el-descriptions__cell) {
  border-color: rgba(0, 0, 0, 0.06);
}
</style>
