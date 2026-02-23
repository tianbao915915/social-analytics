<template>
  <div class="reports-page">
    <h2 class="page-title">报告中心</h2>
    
    <!-- 生成报告 -->
    <div class="generate-report">
      <el-input v-model="reportTitle" placeholder="报告标题" style="width: 300px; margin-right: 12px;" />
      <el-select v-model="reportType" placeholder="报告类型" style="width: 150px; margin-right: 12px;">
        <el-option label="日报" value="daily" />
        <el-option label="周报" value="weekly" />
        <el-option label="月报" value="monthly" />
      </el-select>
      <el-button type="primary" @click="handleGenerateReport">生成报告</el-button>
    </div>
    
    <!-- 报告列表 -->
    <div class="reports-list">
      <el-table :data="reports" style="width: 100%">
        <el-table-column prop="title" label="报告标题" />
        <el-table-column prop="type" label="类型" width="100">
          <template #default="{ row }">
            <el-tag>{{ typeLabel(row.type) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="生成时间" width="180" />
        <el-table-column label="操作" width="150">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleExport(row.id)">导出</el-button>
            <el-button type="info" link @click="handlePreview(row)">预览</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>
    
    <!-- 预览对话框 -->
    <el-dialog v-model="previewVisible" title="报告预览" width="600px">
      <pre class="report-content">{{ previewContent }}</pre>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useAppStore } from '../stores/app'
import api from '../api'
import { ElMessage } from 'element-plus'

const store = useAppStore()

const reportTitle = ref('')
const reportType = ref('daily')
const previewVisible = ref(false)
const previewContent = ref('')

const reports = computed(() => store.reports)

const typeLabel = (type) => {
  const map = { daily: '日报', weekly: '周报', monthly: '月报' }
  return map[type] || type
}

const handleGenerateReport = async () => {
  if (!reportTitle.value.trim()) {
    ElMessage.warning('请输入报告标题')
    return
  }
  
  try {
    await store.createReport(reportTitle.value, reportType.value)
    reportTitle.value = ''
    ElMessage.success('报告生成成功')
  } catch (e) {
    ElMessage.error('生成失败')
  }
}

const handleExport = async (id) => {
  try {
    const res = await api.exportReport(id)
    const url = window.URL.createObjectURL(new Blob([res.data]))
    const link = document.createElement('a')
    link.href = url
    link.download = `report_${id}.txt`
    link.click()
    window.URL.revokeObjectURL(url)
    ElMessage.success('导出成功')
  } catch (e) {
    ElMessage.error('导出失败')
  }
}

const handlePreview = (report) => {
  previewContent.value = report.content || '暂无内容'
  previewVisible.value = true
}

onMounted(() => {
  store.fetchReports()
})
</script>

<style scoped>
.reports-page {
  max-width: 1400px;
}

.page-title {
  font-size: 24px;
  font-weight: 600;
  margin-bottom: 24px;
  color: #1f2937;
}

.generate-report {
  display: flex;
  gap: 12px;
  margin-bottom: 24px;
}

.reports-list {
  background: #fff;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}

.report-content {
  background: #f3f4f6;
  padding: 16px;
  border-radius: 8px;
  white-space: pre-wrap;
  font-size: 14px;
  max-height: 400px;
  overflow-y: auto;
}
</style>
