import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api',
  timeout: 10000,
})

export default {
  // 仪表盘
  getDashboard() {
    return api.get('/dashboard')
  },
  
  // 舆情列表
  getPosts(params) {
    return api.get('/posts', { params })
  },
  
  // 舆情详情
  getPost(id) {
    return api.get(`/posts/${id}`)
  },
  
  // 数据采集
  collectData() {
    return api.post('/collect')
  },
  
  // 关键词
  getKeywords() {
    return api.get('/keywords')
  },
  addKeyword(word, category) {
    return api.post('/keywords', null, { params: { word, category } })
  },
  
  // 情感分析
  analyzeSentiment(text) {
    return api.get('/sentiment/analyze', { params: { text } })
  },
  
  // 词云数据
  getWordcloudData() {
    return api.get('/wordcloud')
  },
  
  // 报告
  getReports() {
    return api.get('/reports')
  },
  createReport(title, type) {
    return api.post('/reports', null, { params: { title, report_type: type } })
  },
  exportReport(id) {
    return api.get(`/reports/${id}/export`, { responseType: 'blob' })
  },
}
