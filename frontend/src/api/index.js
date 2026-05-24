import axios from 'axios'

const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// 请求拦截器
apiClient.interceptors.request.use(
  (config) => {
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// 响应拦截器
apiClient.interceptors.response.use(
  (response) => {
    return response.data
  },
  (error) => {
    const message = error.response?.data?.detail || '请求失败'
    return Promise.reject(new Error(message))
  }
)

// API方法
export default {
  // 健康检查
  healthCheck() {
    return apiClient.get('/health')
  },

  // 条文检索
  searchClauses(data) {
    return apiClient.post('/clauses/search', data)
  },

  // 条文检索（流式）
  searchClausesStream(data) {
    return fetch(`${apiClient.defaults.baseURL}/clauses/search/stream`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(data)
    })
  },

  // 查验清单生成
  generateInspectionList(data) {
    return apiClient.post('/inspection/list', data)
  },

  // 审验报告生成
  generateInspectionReport(data) {
    return apiClient.post('/inspection/report', data)
  },

  // 条文冲突检测
  detectConflicts(data) {
    return apiClient.post('/clauses/conflict-detection', data)
  }
}
