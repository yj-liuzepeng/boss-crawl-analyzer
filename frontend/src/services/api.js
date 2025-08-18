import axios from 'axios'

// 创建axios实例
const api = axios.create({
  baseURL: '/api',
  timeout: 30000
})

// 请求拦截器
api.interceptors.request.use(
  config => {
    return config
  },
  error => {
    return Promise.reject(error)
  }
)

// 响应拦截器
api.interceptors.response.use(
  response => {
    return response.data
  },
  error => {
    console.error('API请求错误:', error)
    const message = error.response?.data?.detail || error.message || '请求失败'
    throw new Error(message)
  }
)

// API方法
export const getCities = () => {
  return api.get('/cities')
}

export const getConfig = () => {
  return api.get('/config')
}

export const updateConfig = (config) => {
  return api.post('/config', config)
}

export const startCrawler = (searchConfig) => {
  return api.post('/crawler/start', searchConfig)
}

export const stopCrawler = (taskId) => {
  return api.post(`/crawler/stop/${taskId}`)
}

export const getCrawlerStatus = () => {
  return api.get('/crawler/status')
}

export const getResults = () => {
  return api.get('/results')
}

export const getResultDetail = (filename) => {
  return api.get(`/results/${filename}`)
}

export const downloadFile = (filename) => {
  const url = `/api/download/${filename}`
  const link = document.createElement('a')
  link.href = url
  link.download = filename
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
}

// 新增API方法
export const getAllTasks = () => {
  return api.get('/crawler/tasks')
}

export const getTaskDetail = (taskId) => {
  return api.get(`/crawler/task/${taskId}`)
}

export const deleteResultFile = (filename) => {
  return api.delete(`/results/${filename}`)
}
