<template>
  <div class="results-modern">
    <!-- 统计概览 -->
    <el-card v-if="currentResult" style="margin-bottom: 20px;">
      <template #header>
        <div style="display: flex; justify-content: space-between; align-items: center;">
          <span>📊 数据概览</span>
          <div>
            <el-button size="small" @click="exportData" type="primary">
              <el-icon><Download /></el-icon>
              导出数据
            </el-button>
            <el-button size="small" @click="refreshResults">
              <el-icon><Refresh /></el-icon>
              刷新
            </el-button>
          </div>
        </div>
      </template>
      
      <el-row :gutter="20">
        <el-col :span="6">
          <el-statistic title="总岗位数" :value="currentResult.total_jobs" />
        </el-col>
        <el-col :span="6">
          <el-statistic title="关键词数" :value="uniqueKeywords.length" />
        </el-col>
        <el-col :span="6">
          <el-statistic title="覆盖城市" :value="uniqueCities.length" />
        </el-col>
        <el-col :span="6">
          <el-statistic title="筛选后" :value="filteredJobs.length" suffix="个岗位" />
        </el-col>
      </el-row>
      
      <!-- 薪资分布简单统计 -->
      <div style="margin-top: 20px;">
        <h4>薪资分布</h4>
        <div class="salary-stats">
          <div v-for="range in salaryRanges" :key="range.label" class="salary-item">
            <span class="salary-label">{{ range.label }}</span>
            <el-progress :percentage="range.percentage" :stroke-width="8" />
            <span class="salary-count">{{ range.count }}个</span>
          </div>
        </div>
      </div>
    </el-card>

    <el-card v-if="currentResult" header="搜索结果">
      <template #header>
        <div style="display: flex; justify-content: space-between; align-items: center;">
          <span>🔍 岗位列表 ({{ filteredJobs.length }} / {{ currentResult.total_jobs }} 个岗位)</span>
          <div class="header-actions">
            <el-tag type="success" size="small" style="margin-right: 10px;">
              筛选命中率: {{ hitRate }}%
            </el-tag>
          </div>
        </div>
      </template>
      
      <!-- 筛选器 -->
      <div class="filters" style="margin-bottom: 20px;">
        <el-row :gutter="20">
          <el-col :span="6">
            <el-input
              v-model="filters.search"
              placeholder="搜索岗位标题或公司"
              clearable
            >
              <template #prefix>
                <el-icon><Search /></el-icon>
              </template>
            </el-input>
          </el-col>
          <el-col :span="4">
            <el-select v-model="filters.city" placeholder="城市" clearable>
              <el-option
                v-for="city in uniqueCities"
                :key="city"
                :label="city"
                :value="city"
              />
            </el-select>
          </el-col>
          <el-col :span="4">
            <el-select v-model="filters.keyword" placeholder="关键词" clearable>
              <el-option
                v-for="keyword in uniqueKeywords"
                :key="keyword"
                :label="keyword"
                :value="keyword"
              />
            </el-select>
          </el-col>
          <el-col :span="4">
            <el-select v-model="filters.experience" placeholder="经验要求" clearable>
              <el-option
                v-for="exp in uniqueExperiences"
                :key="exp"
                :label="exp"
                :value="exp"
              />
            </el-select>
          </el-col>
        </el-row>
      </div>

      <!-- 岗位列表 -->
      <el-table
        :data="filteredJobs"
        style="width: 100%"
        max-height="600"
        @row-click="showJobDetail"
      >
        <el-table-column prop="title" label="岗位标题" min-width="200" show-overflow-tooltip />
        <el-table-column prop="company" label="公司" min-width="150" show-overflow-tooltip />
        <el-table-column prop="salary" label="薪资" min-width="120" />
        <el-table-column prop="work_location" label="地点" min-width="150" show-overflow-tooltip />
        <el-table-column prop="experience_required" label="经验" min-width="100" />
        <el-table-column prop="education_required" label="学历" min-width="80" />
        <el-table-column prop="keyword" label="关键词" min-width="100" />
        <el-table-column label="操作" width="100" align="center">
          <template #default="{ row }">
            <el-button size="small"  @click.stop="openJobUrl(row.url)">
              查看详情
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <el-pagination
        v-if="filteredJobs.length > pageSize"
        v-model:current-page="currentPage"
        :page-size="pageSize"
        :total="filteredJobs.length"
        layout="prev, pager, next, sizes, total"
        style="margin-top: 20px; text-align: center;"
      />
    </el-card>

    <!-- 空状态 -->
    <el-empty v-else description="暂无搜索结果" />

    <!-- 岗位详情弹窗 -->
    <el-dialog
      v-model="detailVisible"
      :title="selectedJob?.title"
      width="70%"
      top="5vh"
    >
      <div v-if="selectedJob" class="job-detail">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="岗位标题">{{ selectedJob.title }}</el-descriptions-item>
          <el-descriptions-item label="公司">{{ selectedJob.company }}</el-descriptions-item>
          <el-descriptions-item label="薪资">{{ selectedJob.salary }}</el-descriptions-item>
          <el-descriptions-item label="地点">{{ selectedJob.work_location }}</el-descriptions-item>
          <el-descriptions-item label="经验要求">{{ selectedJob.experience_required }}</el-descriptions-item>
          <el-descriptions-item label="学历要求">{{ selectedJob.education_required }}</el-descriptions-item>
          <el-descriptions-item label="搜索关键词">{{ selectedJob.keyword }}</el-descriptions-item>
          <el-descriptions-item label="城市">{{ selectedJob.city }}</el-descriptions-item>
        </el-descriptions>

        <div style="margin-top: 20px;">
          <h4>岗位描述</h4>
          <div class="job-description">{{ selectedJob.job_description }}</div>
        </div>

        <div v-if="selectedJob.tags && selectedJob.tags.length > 0" style="margin-top: 20px;">
          <h4>福利标签</h4>
          <el-tag
            v-for="tag in selectedJob.tags"
            :key="tag"
            type="success"
            style="margin-right: 10px; margin-bottom: 5px;"
          >
            {{ tag }}
          </el-tag>
        </div>

        <div v-if="selectedJob.job_requirements" style="margin-top: 20px;">
          <h4>岗位要求</h4>
          <div class="job-requirements">{{ selectedJob.job_requirements }}</div>
        </div>
      </div>

      <template #footer>
        <el-button @click="detailVisible = false">关闭</el-button>
        <el-button type="primary" @click="openJobUrl(selectedJob?.url)">查看原页面</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import Message from '../services/message'
import { useCrawlerStore } from '../stores/crawler'
import * as api from '../services/api'

const crawlerStore = useCrawlerStore()

// 数据
const currentResult = ref(null)
const selectedJob = ref(null)
const detailVisible = ref(false)

// 筛选器
const filters = ref({
  search: '',
  city: '',
  keyword: '',
  experience: ''
})

// 分页
const currentPage = ref(1)
const pageSize = ref(20)

// 计算属性
const uniqueCities = computed(() => {
  if (!currentResult.value) return []
  const cities = [...new Set(currentResult.value.jobs.map(job => job.work_location?.split('·')[0] || job.city))]
  return cities.filter(Boolean)
})

const uniqueKeywords = computed(() => {
  if (!currentResult.value) return []
  return [...new Set(currentResult.value.jobs.map(job => job.keyword))]
})

const uniqueExperiences = computed(() => {
  if (!currentResult.value) return []
  return [...new Set(currentResult.value.jobs.map(job => job.experience_required))]
})

const filteredJobs = computed(() => {
  if (!currentResult.value) return []
  
  let jobs = currentResult.value.jobs
  
  // 搜索过滤
  if (filters.value.search) {
    const search = filters.value.search.toLowerCase()
    jobs = jobs.filter(job => 
      job.title?.toLowerCase().includes(search) ||
      job.company?.toLowerCase().includes(search)
    )
  }
  
  // 城市过滤
  if (filters.value.city) {
    jobs = jobs.filter(job => 
      job.work_location?.includes(filters.value.city) ||
      job.city === filters.value.city
    )
  }
  
  // 关键词过滤
  if (filters.value.keyword) {
    jobs = jobs.filter(job => job.keyword === filters.value.keyword)
  }
  
  // 经验过滤
  if (filters.value.experience) {
    jobs = jobs.filter(job => job.experience_required === filters.value.experience)
  }
  
  return jobs
})

// 计算薪资分布
const salaryRanges = computed(() => {
  if (!currentResult.value) return []
  
  const ranges = [
    { label: '5K以下', min: 0, max: 5, count: 0 },
    { label: '5K-10K', min: 5, max: 10, count: 0 },
    { label: '10K-20K', min: 10, max: 20, count: 0 },
    { label: '20K-30K', min: 20, max: 30, count: 0 },
    { label: '30K以上', min: 30, max: Infinity, count: 0 }
  ]
  
  currentResult.value.jobs.forEach(job => {
    const salary = parseSalary(job.salary)
    if (salary > 0) {
      const range = ranges.find(r => salary >= r.min && salary < r.max)
      if (range) range.count++
    }
  })
  
  const total = currentResult.value.jobs.length
  return ranges.map(range => ({
    ...range,
    percentage: total > 0 ? Math.round((range.count / total) * 100) : 0
  }))
})

// 筛选命中率
const hitRate = computed(() => {
  if (!currentResult.value || currentResult.value.total_jobs === 0) return 0
  return Math.round((filteredJobs.value.length / currentResult.value.total_jobs) * 100)
})

// 解析薪资字符串，返回平均值（K为单位）
const parseSalary = (salaryStr) => {
  if (!salaryStr || salaryStr === '薪资面议') return 0
  
  // 匹配类似 "10-15K" 的格式
  const match = salaryStr.match(/(\d+)-(\d+)K/i)
  if (match) {
    const min = parseInt(match[1])
    const max = parseInt(match[2])
    return (min + max) / 2
  }
  
  // 匹配单个数字如 "15K"
  const singleMatch = salaryStr.match(/(\d+)K/i)
  if (singleMatch) {
    return parseInt(singleMatch[1])
  }
  
  return 0
}

// 加载最新结果
const loadLatestResult = async () => {
  try {
    const results = await api.getResults()
    if (results.length > 0) {
      const latest = results[0]
      currentResult.value = await api.getResultDetail(latest.filename)
    }
  } catch (error) {
    console.error('加载结果失败:', error)
    Message.error('加载结果失败')
  }
}

// 刷新结果
const refreshResults = async () => {
  await loadLatestResult()
  Message.success('结果已刷新')
}

// 显示岗位详情
const showJobDetail = (job) => {
  selectedJob.value = job
  detailVisible.value = true
}

// 打开岗位链接
const openJobUrl = (url) => {
  if (url) {
    window.open(url, '_blank')
  }
}

// 导出数据
const exportData = () => {
  if (!currentResult.value) return
  
  const data = JSON.stringify(filteredJobs.value, null, 2)
  const blob = new Blob([data], { type: 'application/json' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = `boss_jobs_filtered_${new Date().getTime()}.json`
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  URL.revokeObjectURL(url)
  
  Message.success('数据导出成功')
}

// 组件挂载
onMounted(() => {
  loadLatestResult()
  // 监听爬虫完成事件，自动刷新结果
  crawlerStore.$subscribe((mutation, state) => {
    if (!state.isRunning && state.progress === 100) {
      setTimeout(() => {
        loadLatestResult()
      }, 1000) // 延迟1秒刷新，确保文件已保存
    }
  })
})
</script>

<style scoped>
.filters {
  background-color: #f8fafc;
  padding: 15px;
  border-radius: 12px;
  border: 1px solid #e2e8f0;
}

.job-detail {
  max-height: 600px;
  overflow-y: auto;
  scrollbar-width: none; /* Firefox */
  -ms-overflow-style: none; /* IE 10+ */
}

.job-detail::-webkit-scrollbar {
  width: 0; /* Chrome Safari */
}

.job-description,
.job-requirements {
  background-color: #f8fafc;
  padding: 15px;
  border-radius: 12px;
  border: 1px solid #e2e8f0;
  white-space: pre-wrap;
  line-height: 1.6;
}

.el-table {
  cursor: pointer;
}

.el-table tbody tr:hover {
  background-color: #f8fafc;
}

/* 薪资分布样式 */
.salary-stats {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.salary-item {
  display: flex;
  align-items: center;
  gap: 15px;
}

.salary-label {
  min-width: 80px;
  font-size: 14px;
  color: #666;
}

.salary-count {
  min-width: 50px;
  font-size: 12px;
  color: #999;
  text-align: right;
}

.salary-item .el-progress {
  flex: 1;
}

.header-actions {
  display: flex;
  align-items: center;
}

/* 现代化样式增强 */
.results-modern {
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

/* 统计卡片样式 */
:deep(.el-statistic__head) {
  color: #64748b;
  font-weight: 500;
  font-size: 14px;
}

:deep(.el-statistic__content) {
  color: #1f2937;
  font-weight: 700;
}

/* 进度条样式 */
:deep(.el-progress-bar__outer) {
  border-radius: 10px;
  overflow: hidden;
}

:deep(.el-progress-bar__inner) {
  border-radius: 10px;
}
</style>
