<template>
  <div class="dashboard">
    <h2 class="page-title">舆情概览</h2>
    
    <!-- 统计卡片 -->
    <div class="stats-grid">
      <div class="stat-card">
        <div class="stat-icon" style="background: #3b82f6;">
          <span>📊</span>
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ dashboard?.total_posts || 0 }}</div>
          <div class="stat-label">总声量</div>
        </div>
      </div>
      
      <div class="stat-card">
        <div class="stat-icon" style="background: #22c55e;">
          <span>👍</span>
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ dashboard?.positive_ratio || 0 }}%</div>
          <div class="stat-label">正面情感</div>
        </div>
      </div>
      
      <div class="stat-card">
        <div class="stat-icon" style="background: #f59e0b;">
          <span>📈</span>
        </div>
        <div class="stat-content">
          <div class="stat-value" :class="trendClass">
            {{ dashboard?.trend > 0 ? '+' : '' }}{{ dashboard?.trend || 0 }}%
          </div>
          <div class="stat-label">趋势变化</div>
        </div>
      </div>
      
      <div class="stat-card">
        <div class="stat-icon" style="background: #ef4444;">
          <span>⚠️</span>
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ dashboard?.negative_count || 0 }}</div>
          <div class="stat-label">负面舆情</div>
        </div>
      </div>
    </div>
    
    <!-- 图表区域 -->
    <div class="charts-grid">
      <div class="chart-card">
        <h3 class="chart-title">情感分布</h3>
        <div ref="pieChartRef" class="chart"></div>
      </div>
      
      <div class="chart-card">
        <h3 class="chart-title">近期舆情走势</h3>
        <div ref="lineChartRef" class="chart"></div>
      </div>
    </div>
    
    <!-- 最新舆情 -->
    <div class="recent-posts">
      <h3 class="section-title">最新舆情</h3>
      <el-table :data="dashboard?.recent_posts || []" style="width: 100%">
        <el-table-column prop="title" label="标题" />
        <el-table-column prop="source" label="来源" width="100" />
        <el-table-column label="情感" width="100">
          <template #default="{ row }">
            <el-tag :type="sentimentType(row.sentiment)">
              {{ sentimentLabel(row.sentiment) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="likes" label="点赞" width="80" />
        <el-table-column prop="created_at" label="时间" width="180" />
      </el-table>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useAppStore } from '../stores/app'
import * as echarts from 'echarts'

const store = useAppStore()
const pieChartRef = ref(null)
const lineChartRef = ref(null)

const dashboard = computed(() => store.dashboard)

const trendClass = computed(() => {
  if (!dashboard.value) return ''
  return dashboard.value.trend > 0 ? 'trend-up' : 'trend-down'
})

const sentimentType = (sentiment) => {
  const map = { positive: 'success', neutral: 'info', negative: 'danger' }
  return map[sentiment] || 'info'
}

const sentimentLabel = (sentiment) => {
  const map = { positive: '正面', neutral: '中性', negative: '负面' }
  return map[sentiment] || sentiment
}

const initPieChart = () => {
  if (!pieChartRef.value || !dashboard.value) return
  
  const chart = echarts.init(pieChartRef.value)
  const option = {
    tooltip: { trigger: 'item' },
    legend: { bottom: '0%' },
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      avoidLabelOverlap: false,
      itemStyle: { borderRadius: 10, borderColor: '#fff', borderWidth: 2 },
      label: { show: false },
      emphasis: { label: { show: true, fontSize: 14, fontWeight: 'bold' } },
      data: [
        { value: dashboard.value.positive_count, name: '正面', itemStyle: { color: '#22c55e' } },
        { value: dashboard.value.neutral_count, name: '中性', itemStyle: { color: '#f59e0b' } },
        { value: dashboard.value.negative_count, name: '负面', itemStyle: { color: '#ef4444' } },
      ]
    }]
  }
  chart.setOption(option)
}

const initLineChart = () => {
  if (!lineChartRef.value || !dashboard.value) return
  
  const chart = echarts.init(lineChartRef.value)
  
  // 处理趋势数据
  const trendData = dashboard.value.sentiment_trend || []
  const dates = [...new Set(trendData.map(d => d.date))]
  const positiveData = dates.map(d => trendData.find(t => t.date === d && t.sentiment === 'positive')?.count || 0)
  const neutralData = dates.map(d => trendData.find(t => t.date === d && t.sentiment === 'neutral')?.count || 0)
  const negativeData = dates.map(d => trendData.find(t => t.date === d && t.sentiment === 'negative')?.count || 0)
  
  const option = {
    tooltip: { trigger: 'axis' },
    legend: { data: ['正面', '中性', '负面'], bottom: '0%' },
    grid: { left: '3%', right: '4%', bottom: '15%', containLabel: true },
    xAxis: { type: 'category', data: dates, boundaryGap: false },
    yAxis: { type: 'value' },
    series: [
      { name: '正面', type: 'line', data: positiveData, smooth: true, itemStyle: { color: '#22c55e' } },
      { name: '中性', type: 'line', data: neutralData, smooth: true, itemStyle: { color: '#f59e0b' } },
      { name: '负面', type: 'line', data: negativeData, smooth: true, itemStyle: { color: '#ef4444' } },
    ]
  }
  chart.setOption(option)
}

onMounted(async () => {
  await store.fetchDashboard()
  setTimeout(() => {
    initPieChart()
    initLineChart()
  }, 100)
})

watch(dashboard, () => {
  initPieChart()
  initLineChart()
})
</script>

<style scoped>
.dashboard {
  max-width: 1400px;
}

.page-title {
  font-size: 24px;
  font-weight: 600;
  margin-bottom: 24px;
  color: #1f2937;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
  margin-bottom: 24px;
}

.stat-card {
  background: #fff;
  border-radius: 12px;
  padding: 20px;
  display: flex;
  align-items: center;
  box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}

.stat-icon {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  margin-right: 16px;
}

.stat-value {
  font-size: 28px;
  font-weight: 600;
  color: #1f2937;
}

.stat-label {
  font-size: 14px;
  color: #6b7280;
  margin-top: 4px;
}

.trend-up { color: #22c55e; }
.trend-down { color: #ef4444; }

.charts-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
  margin-bottom: 24px;
}

.chart-card {
  background: #fff;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}

.chart-title {
  font-size: 16px;
  font-weight: 600;
  margin-bottom: 16px;
  color: #1f2937;
}

.chart {
  height: 300px;
}

.section-title {
  font-size: 18px;
  font-weight: 600;
  margin-bottom: 16px;
  color: #1f2937;
}

.recent-posts {
  background: #fff;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}

@media (max-width: 1200px) {
  .stats-grid { grid-template-columns: repeat(2, 1fr); }
  .charts-grid { grid-template-columns: 1fr; }
}
</style>
