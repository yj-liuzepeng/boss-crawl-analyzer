<template>
  <div class="resume-container">
    <!-- 页面头部 -->
    <div class="page-header">
      <div class="header-content">
        <div class="title-section">
          <h1 class="page-title">
            <el-icon class="title-icon"><Document /></el-icon>
            简历管理
          </h1>
          <p class="page-description">上传并智能分析简历，提取关键信息和技能标签，AI匹配相关岗位</p>
        </div>
        <div class="action-section">
          <el-button 
            type="primary" 
            size="large" 
            @click="showUploadDialog = true"
            :loading="uploading"
            class="upload-button"
          >
            <el-icon class="button-icon" :class="{ 'loading-spin': uploading }">
              <Upload v-if="!uploading" />
              <Loading v-else />
            </el-icon>
            {{ uploading ? '上传中...' : '上传简历' }}
          </el-button>
        </div>
      </div>
    </div>

    <!-- 统计卡片 -->
    <div class="stats-grid">
      <div class="stat-card" style="--card-accent: #6366f1;">
        <div class="stat-icon total">
          <el-icon><Document /></el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-number">{{ resumeList.length }}</div>
          <div class="stat-label">总简历数</div>
        </div>
      </div>
      <div class="stat-card" style="--card-accent: #10b981;">
        <div class="stat-icon analyzed">
          <el-icon><Check /></el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-number">{{ analyzedCount }}</div>
          <div class="stat-label">已分析</div>
        </div>
      </div>
      <div class="stat-card" style="--card-accent: #f59e0b;">
        <div class="stat-icon pending">
          <el-icon><Clock /></el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-number">{{ pendingCount }}</div>
          <div class="stat-label">待分析</div>
        </div>
      </div>
    </div>

    <!-- 简历列表 -->
    <div class="resume-list-section">
      <div class="section-header">
        <div class="header-info">
          <h3 class="section-title">
            <el-icon class="title-icon"><List /></el-icon>
            简历列表
          </h3>
          <p class="section-desc">管理和分析您的简历文件</p>
        </div>
        <div class="header-actions">
          <el-input
            v-model="searchKeyword"
            placeholder="搜索简历..."
            class="search-input"
            clearable
          >
            <template #prefix>
              <el-icon><Search /></el-icon>
            </template>
          </el-input>
          <el-button @click="refreshResumeList" class="refresh-btn">
            <el-icon><Refresh /></el-icon>
            刷新
          </el-button>
        </div>
      </div>
      
      <div class="table-container">
        <el-table 
          :data="filteredResumeList" 
          v-loading="loading"
          class="resume-table"
          empty-text="暂无简历数据"
          :header-cell-style="{ background: '#f8fafc', color: '#374151', fontWeight: '600' }"
        >
          <el-table-column prop="filename" label="文件名" min-width="200">
            <template #default="scope">
              <div class="filename-cell">
                <el-icon class="file-icon"><Document /></el-icon>
                <span class="filename-text">{{ scope.row.filename }}</span>
              </div>
            </template>
          </el-table-column>
          <el-table-column prop="status" label="状态" min-width="120">
            <template #default="scope">
              <el-tag 
                :type="getStatusType(scope.row.status)"
                size="small"
                class="status-tag"
              >
                {{ getStatusText(scope.row.status) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="userName" label="姓名" min-width="120">
            <template #default="scope">
              <span class="table-text">{{ scope.row.analysis?.UserName || '-' }}</span>
            </template>
          </el-table-column>
          <el-table-column prop="currentPost" label="当前岗位" min-width="150">
            <template #default="scope">
              <span class="table-text">{{ scope.row.analysis?.CurrentPostName || '-' }}</span>
            </template>
          </el-table-column>
          <el-table-column prop="fileSize" label="文件大小" min-width="100">
            <template #default="scope">
              <span class="table-text">{{ formatFileSize(scope.row.fileSize) }}</span>
            </template>
          </el-table-column>
          <el-table-column prop="uploadTime" label="上传时间" min-width="180">
            <template #default="scope">
              <span class="table-text">{{ formatTime(scope.row.uploadTime) }}</span>
            </template>
          </el-table-column>
          <el-table-column label="操作" min-width="250" fixed="right">
            <template #default="scope">
              <div class="action-buttons">
                <el-button 
                  v-if="scope.row.status === 'pending'"
                  type="primary" 
                  size="small" 
                  @click="analyzeResume(scope.row)"
                  :loading="scope.row.analyzing"
                  class="action-btn analyze-btn"
                >
                  <el-icon v-if="!scope.row.analyzing"><VideoPlay /></el-icon>
                  {{ scope.row.analyzing ? '分析中...' : '分析' }}
                </el-button>
                <el-button 
                  v-if="scope.row.status === 'error'"
                  type="warning" 
                  size="small" 
                  @click="retryAnalyze(scope.row)"
                  class="action-btn retry-btn"
                >
                  <el-icon><Refresh /></el-icon>
                  重试
                </el-button>
                <el-button 
                  v-if="scope.row.status === 'error'"
                  type="info" 
                  size="small" 
                  @click="showErrorDetail(scope.row)"
                  class="action-btn error-btn"
                >
                  <el-icon><Warning /></el-icon>
                  错误详情
                </el-button>
                <el-button 
                  v-if="scope.row.status === 'completed'"
                  type="success" 
                  size="small" 
                  @click="viewAnalysis(scope.row)"
                  class="action-btn view-btn"
                >
                  <el-icon><View /></el-icon>
                  查看
                </el-button>
                <el-button 
                  v-if="scope.row.status === 'completed'"
                  type="primary" 
                  size="small" 
                  @click="matchJobs(scope.row)"
                  class="action-btn match-btn"
                >
                  <el-icon><Search /></el-icon>
                  岗位匹配
                </el-button>
                <el-button 
                  type="danger" 
                  size="small" 
                  @click="deleteResume(scope.row)"
                  class="action-btn delete-btn"
                >
                  <el-icon><Delete /></el-icon>
                  删除
                </el-button>
              </div>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </div>

    <!-- 上传对话框 -->
    <el-dialog
      v-model="showUploadDialog"
      width="600px"
      :close-on-click-modal="false"
      class="upload-dialog"
    >
      <template #header>
        <div class="dialog-header">
          <div class="dialog-icon">
            <el-icon><Upload /></el-icon>
          </div>
          <div class="dialog-title-info">
            <h3 class="dialog-title">上传简历</h3>
            <p class="dialog-subtitle">支持 PDF、DOC、DOCX 格式文件</p>
          </div>
        </div>
      </template>
      
      <div class="upload-content">
        <el-upload
          ref="uploadRef"
          class="upload-area"
          drag
          :auto-upload="false"
          :on-change="handleFileChange"
          :before-remove="handleRemove"
          accept=".pdf,.doc,.docx"
          :limit="1"
        >
          <div class="upload-dragger-content">
            <el-icon class="upload-icon"><UploadFilled /></el-icon>
            <div class="upload-text">
              <p class="upload-primary">将简历文件拖拽到此处</p>
              <p class="upload-secondary">或 <em class="upload-link">点击选择文件</em></p>
            </div>
          </div>
          <template #tip>
            <div class="upload-tips">
              <div class="tip-item">
                <el-icon class="tip-icon"><Document /></el-icon>
                <span>支持格式：PDF、DOC、DOCX</span>
              </div>
              <div class="tip-item">
                <el-icon class="tip-icon"><Check /></el-icon>
                <span>文件大小：不超过 10MB</span>
              </div>
            </div>
          </template>
        </el-upload>
      </div>
      
      <template #footer>
        <div class="dialog-actions">
          <el-button @click="showUploadDialog = false" class="cancel-btn">
            取消
          </el-button>
          <el-button 
            type="primary" 
            @click="uploadResume"
            :loading="uploading"
            :disabled="!selectedFile"
            class="upload-btn"
          >
            <el-icon class="btn-icon" :class="{ 'loading-spin': uploading }">
              <Upload v-if="!uploading" />
              <Loading v-else />
            </el-icon>
            {{ uploading ? '上传中...' : '确认上传' }}
          </el-button>
        </div>
      </template>
    </el-dialog>

    <!-- 分析结果对话框 -->
    <el-dialog
      v-model="showAnalysisDialog"
      width="85%"
      :close-on-click-modal="false"
      class="analysis-dialog"
    >
      <template #header>
        <div class="dialog-header">
          <div class="dialog-icon analysis">
            <el-icon><Document /></el-icon>
          </div>
          <div class="dialog-title-info">
            <h3 class="dialog-title">简历分析结果</h3>
            <p class="dialog-subtitle">AI 智能解析的详细信息</p>
          </div>
        </div>
      </template>
      <div v-if="currentAnalysis" class="analysis-content">
        <!-- 基本信息 -->
        <el-card class="analysis-section">
          <template #header>
            <span class="section-title">基本信息</span>
          </template>
          <el-row :gutter="20">
            <el-col :span="8">
              <div class="info-item">
                <span class="label">姓名:</span>
                <span class="value">{{ currentAnalysis.UserName || '-' }}</span>
              </div>
            </el-col>
            <el-col :span="8">
              <div class="info-item">
                <span class="label">性别:</span>
                <span class="value">{{ currentAnalysis.Gender || '-' }}</span>
              </div>
            </el-col>
            <el-col :span="8">
              <div class="info-item">
                <span class="label">手机号:</span>
                <span class="value">{{ currentAnalysis.UserMobile || '-' }}</span>
              </div>
            </el-col>
            <el-col :span="8">
              <div class="info-item">
                <span class="label">邮箱:</span>
                <span class="value">{{ currentAnalysis.EMail || '-' }}</span>
              </div>
            </el-col>
            <el-col :span="8">
              <div class="info-item">
                <span class="label">最高学历:</span>
                <span class="value">{{ currentAnalysis.Degree || '-' }}</span>
              </div>
            </el-col>
            <el-col :span="8">
              <div class="info-item">
                <span class="label">当前岗位:</span>
                <span class="value">{{ currentAnalysis.CurrentPostName || '-' }}</span>
              </div>
            </el-col>
          </el-row>
        </el-card>

        <!-- 工作经历 -->
        <el-card class="analysis-section" v-if="currentAnalysis.WorksList && currentAnalysis.WorksList.length > 0">
          <template #header>
            <span class="section-title">工作经历</span>
          </template>
          <el-timeline>
            <el-timeline-item 
              v-for="(work, index) in currentAnalysis.WorksList" 
              :key="index"
              :timestamp="`${work.WorkBeginTime} - ${work.WorkEndTime || '至今'}`"
            >
              <el-card class="work-item">
                <div class="work-header">
                  <span class="company">{{ work.CompanyName }}</span>
                  <span class="position">{{ work.PostName }}</span>
                </div>
                <div class="work-content" v-if="work.WorkContent">
                  {{ work.WorkContent }}
                </div>
              </el-card>
            </el-timeline-item>
          </el-timeline>
        </el-card>

        <!-- 教育经历 -->
        <el-card class="analysis-section" v-if="currentAnalysis.EducationList && currentAnalysis.EducationList.length > 0">
          <template #header>
            <span class="section-title">教育经历</span>
          </template>
          <el-timeline>
            <el-timeline-item 
              v-for="(edu, index) in currentAnalysis.EducationList" 
              :key="index"
              :timestamp="`${edu.EducationBeginTime} - ${edu.EducationEndTime}`"
            >
              <el-card class="edu-item">
                <div class="edu-header">
                  <span class="school">{{ edu.UniversityName }}</span>
                  <span class="degree">{{ edu.Degree }}</span>
                </div>
                <div class="edu-major" v-if="edu.Major">
                  专业：{{ edu.Major }}
                </div>
              </el-card>
            </el-timeline-item>
          </el-timeline>
        </el-card>

        <!-- 技能标签 -->
        <el-card class="analysis-section" v-if="currentTags && currentTags.length > 0">
          <template #header>
            <span class="section-title">技能标签</span>
          </template>
          <div class="tags-container">
            <div 
              v-for="(tag, index) in currentTags" 
              :key="index"
              class="skill-tag-wrapper"
            >
              <template v-if="typeof tag === 'object' && (tag.level1 || tag.skill)">
                <span class="skill-name">{{ tag.level1 || tag.skill }}</span>
                <span class="skill-level" :class="getLevelClass(tag.level2 || tag.level)">
                  {{ tag.level2 || tag.level }}
                </span>
              </template>
              <template v-else>
                <span class="skill-simple">{{ formatTag(tag) }}</span>
              </template>
            </div>
          </div>
        </el-card>

        <!-- 自我评价 -->
        <el-card class="analysis-section" v-if="currentAnalysis.SelfEvaluation">
          <template #header>
            <span class="section-title">自我评价</span>
          </template>
          <div class="evaluation-content">
            {{ currentAnalysis.SelfEvaluation }}
          </div>
        </el-card>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useRouter } from 'vue-router'
import { Upload, UploadFilled, Document, Search, Refresh, Check, Clock, Loading, List, VideoPlay, View, Delete, Warning } from '@element-plus/icons-vue'

// 响应式数据
const resumeList = ref([])
const loading = ref(false)
const uploading = ref(false)
const searchKeyword = ref('')
const showUploadDialog = ref(false)
const showAnalysisDialog = ref(false)
const selectedFile = ref(null)
const uploadRef = ref(null)
const currentAnalysis = ref(null)
const currentTags = ref([])

// 路由
const router = useRouter()

// 轮询管理
const activePolls = ref(new Map()) // 存储活跃的轮询

// 计算属性
const filteredResumeList = computed(() => {
  if (!searchKeyword.value) return resumeList.value
  return resumeList.value.filter(resume => 
    resume.filename.toLowerCase().includes(searchKeyword.value.toLowerCase()) ||
    (resume.analysis?.UserName && resume.analysis.UserName.toLowerCase().includes(searchKeyword.value.toLowerCase()))
  )
})

const analyzedCount = computed(() => {
  return resumeList.value.filter(resume => resume.status === 'completed').length
})

const pendingCount = computed(() => {
  return resumeList.value.filter(resume => resume.status === 'pending').length
})

// 方法
const refreshResumeList = async () => {
  loading.value = true
  try {
    const response = await fetch('/api/resume/list')
    if (response.ok) {
      const data = await response.json()
      resumeList.value = data.resumes || []
    } else {
      ElMessage.error('获取简历列表失败')
    }
  } catch (error) {
    console.error('获取简历列表失败:', error)
    ElMessage.error('获取简历列表失败')
  } finally {
    loading.value = false
  }
}

const handleFileChange = (file) => {
  selectedFile.value = file
}

const handleRemove = () => {
  selectedFile.value = null
}

const uploadResume = async () => {
  if (!selectedFile.value) {
    ElMessage.warning('请选择要上传的文件')
    return
  }

  uploading.value = true
  const formData = new FormData()
  formData.append('file', selectedFile.value.raw)

  try {
    const response = await fetch('/api/resume/upload', {
      method: 'POST',
      body: formData
    })

    if (response.ok) {
      ElMessage.success('简历上传成功')
      showUploadDialog.value = false
      selectedFile.value = null
      uploadRef.value?.clearFiles()
      await refreshResumeList()
    } else {
      const error = await response.json()
      ElMessage.error(error.message || '上传失败')
    }
  } catch (error) {
    console.error('上传失败:', error)
    ElMessage.error('上传失败')
  } finally {
    uploading.value = false
  }
}

const analyzeResume = async (resume) => {
  resume.analyzing = true
  try {
    const response = await fetch(`/api/resume/analyze/${resume.id}`, {
      method: 'POST'
    })

    if (response.ok) {
      ElMessage.success('简历分析已开始，正在处理中...')
      // 开始轮询检查分析状态
      startPollingAnalysisStatus(resume.id)
    } else {
      const error = await response.json()
      ElMessage.error(error.message || '分析启动失败')
      resume.analyzing = false
    }
  } catch (error) {
    console.error('分析启动失败:', error)
    ElMessage.error('分析启动失败')
    resume.analyzing = false
  }
}

// 轮询检查分析状态
const startPollingAnalysisStatus = (resumeId) => {
  // 如果已经有该简历的轮询，先清除
  if (activePolls.value.has(resumeId)) {
    const existingPoll = activePolls.value.get(resumeId)
    clearInterval(existingPoll.interval)
    clearTimeout(existingPoll.timeout)
    activePolls.value.delete(resumeId)
  }

  const pollInterval = setInterval(async () => {
    try {
      const response = await fetch('/api/resume/list')
      if (response.ok) {
        const data = await response.json()
        const updatedResumes = data.resumes || []
        const targetResume = updatedResumes.find(r => r.id === resumeId)
        
        if (targetResume) {
          // 找到对应的简历项并更新状态
          const resumeIndex = resumeList.value.findIndex(r => r.id === resumeId)
          if (resumeIndex !== -1) {
            // 如果状态已经不是pending或analyzing，说明分析完成
            if (targetResume.status === 'completed') {
              resumeList.value[resumeIndex] = { ...targetResume, analyzing: false }
              ElMessage.success(`简历 "${targetResume.filename}" 分析完成！`)
              stopPolling(resumeId)
            } else if (targetResume.status === 'error') {
              resumeList.value[resumeIndex] = { ...targetResume, analyzing: false }
              
              // 显示详细的错误信息
              const errorMsg = targetResume.errorMessage || '未知错误'
              let displayMsg = `简历 "${targetResume.filename}" 分析失败`
              
              // 根据错误类型给出不同的提示
              if (errorMsg.includes('Error code: 401') && errorMsg.includes("You didn't provide an API key")) {
                displayMsg += '：API密钥未配置，请检查配置'
              } else if (errorMsg.includes('Error code: 429')) {
                displayMsg += '：API调用频率限制，请稍后重试'
              } else if (errorMsg.includes('文件内容提取失败')) {
                displayMsg += '：文件解析失败，请检查文件格式'
              } else if (errorMsg.includes('network') || errorMsg.includes('timeout')) {
                displayMsg += '：网络连接错误'
              } else {
                displayMsg += '，点击"错误详情"查看具体原因'
              }
              
              ElMessage.error(displayMsg)
              stopPolling(resumeId)
            } else {
              // 仍在分析中，更新状态但保持analyzing为true
              resumeList.value[resumeIndex] = { ...targetResume, analyzing: true }
            }
          }
        }
      }
    } catch (error) {
      console.error('轮询状态检查失败:', error)
      // 继续轮询，不中断
    }
  }, 2000) // 每2秒检查一次

  // 设置最大轮询时间为5分钟，避免无限轮询
  const pollTimeout = setTimeout(() => {
    stopPolling(resumeId)
    // 如果还在分析中，手动停止analyzing状态
    const resumeIndex = resumeList.value.findIndex(r => r.id === resumeId)
    if (resumeIndex !== -1 && resumeList.value[resumeIndex].analyzing) {
      resumeList.value[resumeIndex].analyzing = false
      ElMessage.warning('分析时间较长，请手动刷新查看结果')
    }
  }, 300000) // 5分钟超时

  // 存储轮询信息
  activePolls.value.set(resumeId, {
    interval: pollInterval,
    timeout: pollTimeout
  })
}

// 停止指定简历的轮询
const stopPolling = (resumeId) => {
  if (activePolls.value.has(resumeId)) {
    const poll = activePolls.value.get(resumeId)
    clearInterval(poll.interval)
    clearTimeout(poll.timeout)
    activePolls.value.delete(resumeId)
  }
}

// 清理所有轮询
const clearAllPolls = () => {
  activePolls.value.forEach((poll) => {
    clearInterval(poll.interval)
    clearTimeout(poll.timeout)
  })
  activePolls.value.clear()
}

const viewAnalysis = async (resume) => {
  try {
    const response = await fetch(`/api/resume/analysis/${resume.id}`)
    if (response.ok) {
      const data = await response.json()
      currentAnalysis.value = data.analysis
      currentTags.value = data.tags || []
      showAnalysisDialog.value = true
    } else {
      ElMessage.error('获取分析结果失败')
    }
  } catch (error) {
    console.error('获取分析结果失败:', error)
    ElMessage.error('获取分析结果失败')
  }
}

const deleteResume = async (resume) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除简历 "${resume.filename}" 吗？`,
      '确认删除',
      {
        confirmButtonText: '删除',
        cancelButtonText: '取消',
        type: 'warning',
      }
    )

    const response = await fetch(`/api/resume/delete/${resume.id}`, {
      method: 'DELETE'
    })

    if (response.ok) {
      ElMessage.success('删除成功')
      await refreshResumeList()
    } else {
      ElMessage.error('删除失败')
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除失败:', error)
      ElMessage.error('删除失败')
    }
  }
}

// 岗位匹配功能
const matchJobs = async (resume) => {
  try {
    ElMessage.info('正在分析简历并匹配岗位...')
    
    // 获取简历分析结果
    const response = await fetch(`/api/resume/analysis/${resume.id}`)
    if (!response.ok) {
      ElMessage.error('获取简历分析结果失败')
      return
    }

    const data = await response.json()
    const analysis = data.analysis

    // 提取求职关键词
    let jobKeywords = extractJobKeywords(analysis)
    
    // 如果常规方法提取不到关键词，使用AI推断
    if (jobKeywords.length === 0) {
      ElMessage.info('正在使用AI智能推断求职意向...')
      
      try {
        const inferResponse = await fetch(`/api/resume/infer-jobs/${resume.id}`, {
          method: 'POST'
        })
        
        if (inferResponse.ok) {
          const inferData = await inferResponse.json()
          if (inferData.success && inferData.job_intentions && inferData.job_intentions.length > 0) {
            jobKeywords = inferData.job_intentions
            ElMessage.success(`AI智能推断出 ${jobKeywords.length} 个相关岗位`)
          }
        }
      } catch (inferError) {
        console.error('AI推断失败:', inferError)
        ElMessage.warning('AI推断失败，将使用默认关键词')
      }
    }
    
    // 如果仍然没有关键词，使用默认值
    if (jobKeywords.length === 0) {
      jobKeywords = ['产品经理', '项目经理']
      ElMessage.warning('未能提取到明确的求职意向，使用通用岗位关键词')
    }

    // 跳转到Home页面并传递关键词
    const keywordString = jobKeywords.join(',')
    router.push({
      path: '/',
      query: {
        keywords: keywordString,
        from: 'resume-match'
      }
    })

    ElMessage.success(`已为您匹配 ${jobKeywords.length} 个相关岗位关键词`)
  } catch (error) {
    console.error('岗位匹配失败:', error)
    ElMessage.error('岗位匹配失败')
  }
}

// 重试分析
const retryAnalyze = async (resume) => {
  try {
    // 重置状态为pending
    resume.status = 'pending'
    resume.errorMessage = null
    
    // 调用分析函数
    await analyzeResume(resume)
  } catch (error) {
    console.error('重试分析失败:', error)
    ElMessage.error('重试分析失败')
  }
}

// 显示错误详情
const showErrorDetail = (resume) => {
  const errorMessage = resume.errorMessage || '未知错误'
  
  // 解析并美化错误信息
  let displayMessage = errorMessage
  
  // 处理常见的API错误
  if (errorMessage.includes('Error code: 401')) {
    if (errorMessage.includes("You didn't provide an API key")) {
      displayMessage = '🔑 API密钥未配置\n\n请检查以下配置：\n• QWEN_API_KEY 是否正确设置\n• API密钥是否有效\n• 网络连接是否正常'
    } else {
      displayMessage = '🚫 API认证失败\n\n请检查API密钥是否正确'
    }
  } else if (errorMessage.includes('Error code: 429')) {
    displayMessage = '⏰ API调用频率限制\n\n请稍后重试，或检查API配额'
  } else if (errorMessage.includes('Error code: 500')) {
    displayMessage = '🛠️ API服务器错误\n\n服务器暂时无法处理请求，请稍后重试'
  } else if (errorMessage.includes('文件内容提取失败')) {
    displayMessage = '📄 文件解析失败\n\n可能原因：\n• PDF文件损坏\n• 文件格式不支持\n• 文件内容为图片格式'
  } else if (errorMessage.includes('network') || errorMessage.includes('timeout')) {
    displayMessage = '🌐 网络连接错误\n\n请检查网络连接后重试'
  }
  
  ElMessageBox.alert(displayMessage, '分析失败详情', {
    confirmButtonText: '知道了',
    type: 'error',
    customStyle: {
      width: '500px'
    }
  })
}

// 从简历分析结果中提取求职关键词
const extractJobKeywords = (analysis) => {
  const keywords = []
  
  try {
    // 1. 从求职意向列表中提取
    if (analysis.JobIntentionList && analysis.JobIntentionList.length > 0) {
      analysis.JobIntentionList.forEach(intention => {
        if (intention.PostName) {
          keywords.push(intention.PostName)
        }
      })
    }

    // 2. 从当前岗位中提取
    if (analysis.CurrentPostName) {
      keywords.push(analysis.CurrentPostName)
    }

    // 3. 从工作经历中提取岗位名称
    if (analysis.WorksList && analysis.WorksList.length > 0) {
      // 取最近的工作经历岗位
      const recentWork = analysis.WorksList[0]
      if (recentWork && recentWork.PostName) {
        keywords.push(recentWork.PostName)
      }
    }

    // 去重并过滤空值
    const uniqueKeywords = [...new Set(keywords)]
      .filter(keyword => keyword && keyword.trim())
      .map(keyword => keyword.trim())

    // 限制关键词数量，取前3个最相关的
    return uniqueKeywords.slice(0, 3)
  } catch (error) {
    console.error('提取求职关键词失败:', error)
    return []
  }
}

const getStatusType = (status) => {
  const types = {
    pending: 'warning',
    analyzing: 'primary',
    completed: 'success',
    error: 'danger'
  }
  return types[status] || 'info'
}

const getStatusText = (status) => {
  const texts = {
    pending: '待分析',
    analyzing: '分析中',
    completed: '已完成',
    error: '分析失败'
  }
  return texts[status] || '未知'
}

const formatTime = (timestamp) => {
  if (!timestamp) return '-'
  return new Date(timestamp).toLocaleString('zh-CN')
}

const formatFileSize = (bytes) => {
  if (!bytes || bytes === 0) return '-'
  
  const units = ['B', 'KB', 'MB', 'GB']
  let size = bytes
  let unitIndex = 0
  
  while (size >= 1024 && unitIndex < units.length - 1) {
    size /= 1024
    unitIndex++
  }
  
  return `${size.toFixed(unitIndex === 0 ? 0 : 1)} ${units[unitIndex]}`
}

const formatTag = (tag) => {
  if (typeof tag === 'object') {
    // 如果是技能标签对象，格式为 {level1: "技能名", level2: "级别"}
    if (tag.level1 && tag.level2) {
      return `${tag.level1} ${tag.level2}`
    }
    // 如果是旧格式 {skill: "技能名", level: "级别"}，保持兼容
    if (tag.skill && tag.level) {
      return `${tag.skill} ${tag.level}`
    }
    // 如果是其他多级标签对象，显示最后一级
    const levels = Object.values(tag)
    return levels[levels.length - 1] || '未知标签'
  }
  return tag
}

// 根据技能掌握程度返回对应的样式类
const getLevelClass = (level) => {
  if (!level) return 'level-default'
  
  const levelMap = {
    '精通': 'level-expert',
    '熟练': 'level-proficient', 
    '熟悉': 'level-familiar',
    '了解': 'level-basic',
    '持有': 'level-certified'
  }
  
  return levelMap[level] || 'level-default'
}

// 生命周期
onMounted(async () => {
  await refreshResumeList()
  // 检查是否有正在分析的简历，为它们启动轮询
  checkAndStartPollingForAnalyzing()
})

// 检查并启动正在分析的简历的轮询
const checkAndStartPollingForAnalyzing = () => {
  resumeList.value.forEach(resume => {
    if (resume.status === 'analyzing' || resume.analyzing) {
      // 为正在分析的简历启动轮询
      resume.analyzing = true
      startPollingAnalysisStatus(resume.id)
    }
  })
}

// 组件卸载时清理所有轮询
onUnmounted(() => {
  clearAllPolls()
})
</script>

<style scoped>
/* 主容器样式 */
.resume-container {
  padding: 0;
  min-height: calc(100vh - 72px);
  background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
  position: relative;
}

.resume-container::before {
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

/* 页面头部 */
.page-header {
  background: linear-gradient(135deg, #e2d6ff 0%, #f2f2ff 100%);
  border-radius: 24px;
  padding: 32px;
  margin-bottom: 32px;
  position: relative;
  overflow: hidden;
  box-shadow: 0 10px 20px rgba(99, 102, 241, 0.25);
}

.page-header::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(135deg, rgba(255, 255, 255, 0.1) 0%, rgba(255, 255, 255, 0.05) 100%);
  pointer-events: none;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  position: relative;
  z-index: 1;
}

.title-section {
  flex: 1;
}

.page-title {
  font-size: 32px;
  font-weight: 700;
  margin: 0 0 12px 0;
  display: flex;
  align-items: center;
  gap: 12px;
  color: #5b21b6;
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.title-icon {
  font-size: 36px;
  color: #8b5cf6;
}

.page-description {
  font-size: 16px;
  color: #6b46c1;
  opacity: 0.9;
  margin: 0;
  font-weight: 400;
}

.action-section {
  flex-shrink: 0;
}

.upload-button {
  height: 48px;
  border-radius: 12px;
  font-weight: 600;
  font-size: 16px;
  background: linear-gradient(135deg, #ffffff 0%, #f7fafc 100%);
  border: 2px solid rgba(139, 92, 246, 0.2);
  color: #ffffff;
  transition: all 0.3s ease;
  box-shadow: 0 4px 15px rgba(139, 92, 246, 0.2);
  backdrop-filter: blur(10px);
  padding: 0 24px;
}

.upload-button:hover {
  background: linear-gradient(135deg, #f1f5f9 0%, #e2e8f0 100%);
  transform: translateY(-2px);
  box-shadow: 0 8px 20px rgba(139, 92, 246, 0.3);
  border-color: rgba(139, 92, 246, 0.4);
}

.button-icon {
  margin-right: 8px;
  font-size: 18px;
}

/* Loading旋转动画 */
@keyframes loading-spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.loading-spin {
  animation: loading-spin 1s linear infinite;
}

/* 统计卡片 */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 24px;
  margin-bottom: 32px;
  position: relative;
  z-index: 1;
}

.stat-card {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 24px;
  background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
  border-radius: 16px;
  border: 1px solid #e2e8f0;
  transition: all 0.3s ease;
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
  height: 3px;
  background: var(--card-accent, #6366f1);
}

.stat-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.1);
  border-color: #cbd5e1;
}

.stat-icon {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 20px;
  flex-shrink: 0;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  transition: all 0.3s ease;
}

.stat-icon.total {
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
}

.stat-icon.analyzed {
  background: linear-gradient(135deg, #10b981 0%, #059669 100%);
}

.stat-icon.pending {
  background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
}

.stat-info {
  flex: 1;
}

.stat-number {
  font-size: 24px;
  font-weight: 700;
  color: #0f172a;
  margin-bottom: 4px;
  line-height: 1.2;
  letter-spacing: -0.025em;
}

.stat-label {
  font-size: 14px;
  color: #64748b;
  font-weight: 600;
  line-height: 1.2;
  letter-spacing: 0.25px;
}

/* 简历列表区域 */
.resume-list-section {
  background: rgba(255, 255, 255, 0.95);
  border-radius: 24px;
  padding: 32px;
  backdrop-filter: blur(20px);
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.3);
  position: relative;
  z-index: 1;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 24px;
  padding-bottom: 16px;
  border-bottom: 1px solid rgba(0, 0, 0, 0.06);
}

.header-info {
  flex: 1;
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

.header-actions {
  display: flex;
  align-items: center;
  gap: 12px;
}

.search-input {
  width: 250px;
}

.refresh-btn {
  border-radius: 8px;
  font-weight: 600;
}

.table-container {
  background: #f8fafc;
  border-radius: 12px;
  padding: 16px;
  border: 1px solid #e2e8f0;
}

/* 表格样式 */
.resume-table {
  background: white;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.filename-cell {
  display: flex;
  align-items: center;
  gap: 10px;
}

.file-icon {
  color: #6366f1;
  font-size: 18px;
}

.filename-text {
  font-weight: 500;
  color: #1f2937;
}

.table-text {
  color: #374151;
  font-weight: 500;
}

.status-tag {
  border-radius: 6px;
  font-weight: 600;
}

.action-buttons {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
}

.action-btn {
  border-radius: 6px;
  font-weight: 600;
  padding: 4px 12px;
  font-size: 12px;
  transition: all 0.3s ease;
}

.analyze-btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 2px 8px rgba(99, 102, 241, 0.3);
}

.view-btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 2px 8px rgba(16, 185, 129, 0.3);
}

.delete-btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 2px 8px rgba(239, 68, 68, 0.3);
}

.match-btn {
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
  border: none;
  color: white;
}

.match-btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 2px 8px rgba(99, 102, 241, 0.4);
  background: linear-gradient(135deg, #5b21b6 0%, #7c3aed 100%);
}

.retry-btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 2px 8px rgba(245, 158, 11, 0.3);
}

.error-btn {
  background: linear-gradient(135deg, #64748b 0%, #475569 100%);
  border: none;
  color: white;
}

.error-btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 2px 8px rgba(100, 116, 139, 0.3);
  background: linear-gradient(135deg, #475569 0%, #334155 100%);
}

/* 对话框样式 */
.upload-dialog,
.analysis-dialog {
  border-radius: 16px;
  overflow: hidden;
}

.upload-dialog :deep(.el-dialog__header),
.analysis-dialog :deep(.el-dialog__header) {
  padding: 0;
  margin: 0;
}

.upload-dialog :deep(.el-dialog__body),
.analysis-dialog :deep(.el-dialog__body) {
  padding: 0 24px 24px 24px;
}

.upload-dialog :deep(.el-dialog__footer),
.analysis-dialog :deep(.el-dialog__footer) {
  padding: 0 24px 24px 24px;
}

.dialog-header {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 24px;
  background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%);
  border-bottom: 1px solid #e2e8f0;
}

.dialog-icon {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
  color: white;
  font-size: 20px;
  box-shadow: 0 4px 12px rgba(99, 102, 241, 0.3);
}

.dialog-icon.analysis {
  background: linear-gradient(135deg, #10b981 0%, #059669 100%);
  box-shadow: 0 4px 12px rgba(16, 185, 129, 0.3);
}

.dialog-title-info {
  flex: 1;
}

.dialog-title {
  margin: 0 0 4px 0;
  font-size: 18px;
  font-weight: 700;
  color: #1f2937;
}

.dialog-subtitle {
  margin: 0;
  font-size: 14px;
  color: #64748b;
  font-weight: 500;
}

/* 上传区域样式 */
.upload-content {
  padding: 20px 0;
}

.upload-area {
  margin-bottom: 20px;
}

.upload-area :deep(.el-upload-dragger) {
  border: 2px dashed #d1d5db;
  border-radius: 12px;
  background: #f9fafb;
  padding: 40px 20px;
  transition: all 0.3s ease;
}

.upload-area :deep(.el-upload-dragger:hover) {
  border-color: #6366f1;
  background: rgba(99, 102, 241, 0.05);
}

.upload-dragger-content {
  text-align: center;
}

.upload-icon {
  font-size: 48px;
  color: #6b7280;
  margin-bottom: 16px;
  transition: all 0.3s ease;
}

.upload-area :deep(.el-upload-dragger:hover) .upload-icon {
  color: #6366f1;
  transform: scale(1.1);
}

.upload-text {
  margin: 0;
}

.upload-primary {
  font-size: 16px;
  font-weight: 600;
  color: #374151;
  margin: 0 0 4px 0;
}

.upload-secondary {
  font-size: 14px;
  color: #6b7280;
  margin: 0;
}

.upload-link {
  color: #6366f1;
  font-weight: 600;
  text-decoration: none;
}

.upload-tips {
  display: flex;
  justify-content: center;
  gap: 32px;
  margin-top: 16px;
  padding: 16px;
  background: #eff6ff;
  border-radius: 8px;
  border: 1px solid #bfdbfe;
}

.tip-item {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  color: #1e40af;
  font-weight: 500;
}

.tip-icon {
  color: #3b82f6;
  font-size: 14px;
}

/* 对话框按钮 */
.dialog-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}

.cancel-btn {
  border-radius: 8px;
  font-weight: 600;
}

.upload-btn {
  border-radius: 8px;
  font-weight: 600;
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
  border: none;
}

.upload-btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(99, 102, 241, 0.4);
}

.btn-icon {
  margin-right: 6px;
  font-size: 14px;
}

/* 分析结果样式 */
.analysis-content {
  max-height: 70vh;
  overflow-y: auto;
  padding: 0 4px;
}

.analysis-section {
  margin-bottom: 24px;
  border: none !important;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08) !important;
  border-radius: 12px !important;
  overflow: hidden;
}

.analysis-section :deep(.el-card__header) {
  background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%);
  border-bottom: 1px solid #e2e8f0;
  padding: 16px 20px;
}

.analysis-section .section-title {
  font-size: 16px;
  font-weight: 700;
  color: #1f2937;
  background: none;
  -webkit-text-fill-color: unset;
}

.info-item {
  display: flex;
  align-items: center;
  margin-bottom: 16px;
  padding: 12px;
  background: #f9fafb;
  border-radius: 8px;
  border: 1px solid #f3f4f6;
}

.info-item .label {
  font-weight: 600;
  color: #374151;
  min-width: 100px;
  font-size: 14px;
}

.info-item .value {
  color: #1f2937;
  font-weight: 500;
  font-size: 14px;
}

/* 工作经历样式 */
.work-item, .edu-item {
  border: none !important;
  box-shadow: 0 1px 6px rgba(0, 0, 0, 0.08) !important;
  margin-bottom: 12px;
  border-radius: 8px !important;
}

.work-header, .edu-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
  padding-bottom: 8px;
  border-bottom: 1px solid #f3f4f6;
}

.company, .school {
  font-weight: 700;
  color: #1f2937;
  font-size: 15px;
}

.position, .degree {
  color: #6366f1;
  font-weight: 600;
  font-size: 14px;
}

.work-content, .edu-major {
  color: #64748b;
  line-height: 1.6;
  font-size: 14px;
}

/* 技能标签样式 */
.tags-container {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.skill-tag-wrapper {
  display: inline-flex;
  align-items: center;
  background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%);
  border-radius: 20px;
  border: 1px solid #e2e8f0;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  transition: all 0.3s ease;
  font-size: 14px;
}

.skill-tag-wrapper:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.12);
  border-color: #cbd5e1;
}

.skill-name {
  padding: 8px 12px;
  font-weight: 600;
  color: #1f2937;
  background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
  border-right: 1px solid rgba(0, 0, 0, 0.08);
}

.skill-level {
  padding: 8px 12px;
  font-weight: 600;
  font-size: 12px;
  color: white;
  text-shadow: 0 1px 2px rgba(0, 0, 0, 0.1);
  letter-spacing: 0.5px;
}

/* 不同掌握程度的颜色 */
.skill-level.level-expert {
  background: linear-gradient(135deg, #dc2626 0%, #b91c1c 100%);
}

.skill-level.level-proficient {
  background: linear-gradient(135deg, #ea580c 0%, #c2410c 100%);
}

.skill-level.level-familiar {
  background: linear-gradient(135deg, #ca8a04 0%, #a16207 100%);
}

.skill-level.level-basic {
  background: linear-gradient(135deg, #16a34a 0%, #15803d 100%);
}

.skill-level.level-certified {
  background: linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%);
}

.skill-level.level-default {
  background: linear-gradient(135deg, #6b7280 0%, #4b5563 100%);
}

/* 简单标签样式（兼容旧格式） */
.skill-simple {
  background: linear-gradient(135deg, #6366f1, #8b5cf6);
  color: white;
  padding: 10px 20px;
  border-radius: 20px;
  font-weight: 600;
  font-size: 14px;
  box-shadow: 0 2px 8px rgba(99, 102, 241, 0.3);
  transition: all 0.3s ease;
}

.skill-tag-wrapper:hover .skill-simple {
  transform: none;
}

/* 自我评价样式 */
.evaluation-content {
  color: #374151;
  line-height: 1.8;
  white-space: pre-wrap;
  font-size: 14px;
  padding: 16px;
  background: #f9fafb;
  border-radius: 8px;
  border: 1px solid #f3f4f6;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .page-header {
    padding: 24px;
    margin-bottom: 24px;
  }

  .header-content {
    flex-direction: column;
    gap: 20px;
    text-align: center;
  }

  .stats-grid {
    grid-template-columns: 1fr;
    gap: 16px;
  }

  .section-header {
    flex-direction: column;
    gap: 16px;
    align-items: stretch;
  }

  .header-actions {
    flex-direction: column;
    gap: 12px;
  }

  .search-input {
    width: 100%;
  }

  .resume-list-section {
    padding: 24px;
  }

  .table-container {
    padding: 12px;
  }

  .action-buttons {
    justify-content: center;
  }

  .upload-tips {
    flex-direction: column;
    gap: 12px;
    text-align: center;
  }

  .dialog-actions {
    flex-direction: column;
  }

  .upload-btn,
  .cancel-btn {
    width: 100%;
  }
}
</style>
