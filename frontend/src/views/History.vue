<template>
  <div class="history">
    <el-card header="历史记录">
      <template #header>
        <div style="display: flex; justify-content: space-between; align-items: center;">
          <span>历史记录</span>
          <el-button size="small" @click="loadHistory">刷新</el-button>
        </div>
      </template>
      
      <el-table :data="historyList" style="width: 100%" :empty-text="''">
        <el-table-column prop="filename" label="文件名" min-width="300" />
        <el-table-column label="大小" min-width="100">
          <template #default="{ row }">
            {{ formatFileSize(row.size) }}
          </template>
        </el-table-column>
        <el-table-column label="创建时间" min-width="180">
          <template #default="{ row }">
            {{ formatDate(row.created_time) }}
          </template>
        </el-table-column>
        <el-table-column label="修改时间" min-width="180">
          <template #default="{ row }">
            {{ formatDate(row.modified_time) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200">
          <template #default="{ row }">
            <el-button size="small" @click="viewResult(row.filename)">查看</el-button>
            <el-button size="small" type="primary" @click="downloadFile(row.filename)">下载</el-button>
            <el-button size="small" type="danger" @click="deleteFile(row.filename)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-empty v-if="historyList.length === 0" description="暂无历史记录" />
    </el-card>

    <!-- 查看结果弹窗 -->
    <el-dialog
      v-model="viewVisible"
      title="查看结果"
      width="90%"
      top="5vh"
    >
      <div v-if="viewData">
        <el-descriptions :column="2" border style="margin-bottom: 20px;">
          <el-descriptions-item label="文件名">{{ selectedFilename }}</el-descriptions-item>
          <el-descriptions-item label="岗位总数">{{ viewData.total_jobs }}</el-descriptions-item>
        </el-descriptions>

        <el-table :data="viewData.jobs" max-height="500" style="width: 100%" :empty-text="''">
          <el-table-column prop="title" label="岗位标题" min-width="200" show-overflow-tooltip />
          <el-table-column prop="company" label="公司" min-width="150" show-overflow-tooltip />
          <el-table-column prop="salary" label="薪资" min-width="120" />
          <el-table-column prop="work_location" label="地点" min-width="150" show-overflow-tooltip />
          <el-table-column prop="experience_required" label="经验" min-width="100" />
          <el-table-column prop="education_required" label="学历" min-width="80" />
          <el-table-column prop="keyword" label="关键词" min-width="100" />
        </el-table>
      </div>

      <template #footer>
        <el-button @click="viewVisible = false">关闭</el-button>
        <el-button type="primary" @click="downloadFile(selectedFilename)">下载此文件</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessageBox } from 'element-plus'
import Message from '../services/message'
import * as api from '../services/api'

// 数据
const historyList = ref([])
const viewVisible = ref(false)
const selectedFilename = ref('')
const viewData = ref(null)

// 加载历史记录
const loadHistory = async () => {
  try {
    historyList.value = await api.getResults()
  } catch (error) {
    console.error('加载历史记录失败:', error)
    Message.error('加载历史记录失败')
  }
}

// 查看结果
const viewResult = async (filename) => {
  try {
    selectedFilename.value = filename
    viewData.value = await api.getResultDetail(filename)
    viewVisible.value = true
  } catch (error) {
    console.error('查看结果失败:', error)
    Message.error('查看结果失败')
  }
}

// 下载文件
const downloadFile = (filename) => {
  try {
    api.downloadFile(filename)
    Message.success('文件下载开始')
  } catch (error) {
    console.error('下载文件失败:', error)
    Message.error('下载文件失败')
  }
}

// 删除文件
const deleteFile = async (filename) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除文件 "${filename}" 吗？此操作不可恢复。`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning',
      }
    )
    
    await api.deleteResultFile(filename)
    Message.success('文件删除成功')
    await loadHistory() // 刷新列表
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除文件失败:', error)
      Message.error('删除文件失败')
    }
  }
}

// 格式化文件大小
const formatFileSize = (bytes) => {
  if (bytes === 0) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
}

// 格式化日期
const formatDate = (dateString) => {
  return new Date(dateString).toLocaleString('zh-CN')
}

// 组件挂载
onMounted(() => {
  loadHistory()
})
</script>

<style scoped>
.el-table {
  margin-top: 20px;
  cursor: pointer;
}

.el-table tbody tr:hover {
  background-color: #f8fafc;
}

/* 现代化样式增强 */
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
</style>
