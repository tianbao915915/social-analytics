import { defineStore } from 'pinia'
import api from '../api'

export const useAppStore = defineStore('app', {
  state: () => ({
    dashboard: null,
    posts: [],
    keywords: [],
    reports: [],
    loading: false,
  }),
  
  actions: {
    async fetchDashboard() {
      this.loading = true
      try {
        const res = await api.getDashboard()
        this.dashboard = res.data
      } finally {
        this.loading = false
      }
    },
    
    async fetchPosts(params = {}) {
      this.loading = true
      try {
        const res = await api.getPosts(params)
        this.posts = res.data
      } finally {
        this.loading = false
      }
    },
    
    async fetchKeywords() {
      const res = await api.getKeywords()
      this.keywords = res.data
    },
    
    async fetchReports() {
      const res = await api.getReports()
      this.reports = res.data
    },
    
    async collectData() {
      const res = await api.collectData()
      await this.fetchDashboard()
      return res.data
    },
    
    async createReport(title, type) {
      const res = await api.createReport(title, type)
      await this.fetchReports()
      return res.data
    },
  },
})
