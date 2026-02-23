<template>
  <div class="keywords-page">
    <h2 class="page-title">关键词监控</h2>
    
    <!-- 添加关键词 -->
    <div class="add-keyword">
      <el-input v-model="newKeyword" placeholder="输入关键词" style="width: 200px; margin-right: 12px;" />
      <el-input v-model="newCategory" placeholder="分类" style="width: 150px; margin-right: 12px;" />
      <el-button type="primary" @click="handleAddKeyword">添加</el-button>
    </div>
    
    <div class="keywords-content">
      <!-- 词云 -->
      <div class="wordcloud-card">
        <h3 class="card-title">关键词词云</h3>
        <div ref="wordcloudRef" class="wordcloud"></div>
      </div>
      
      <!-- 关键词列表 -->
      <div class="keywords-list-card">
        <h3 class="card-title">关键词列表</h3>
        <div class="keywords-table">
          <el-table :data="keywords" height="400">
            <el-table-column prop="word" label="关键词" />
            <el-table-column prop="category" label="分类" width="120" />
            <el-table-column prop="frequency" label="频次" width="80" />
          </el-table>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useAppStore } from '../stores/app'
import api from '../api'
import * as echarts from 'echarts'
import { ElMessage } from 'element-plus'

const store = useAppStore()
const wordcloudRef = ref(null)
const newKeyword = ref('')
const newCategory = ref('')

const keywords = computed(() => store.keywords)

const initWordcloud = () => {
  if (!wordcloudRef.value || !keywords.value.length) return
  
  // 模拟词云数据
  const data = keywords.value.map(k => ({
    name: k.word,
    value: k.frequency * 10 + Math.random() * 50
  }))
  
  const chart = echarts.init(wordcloudRef.value)
  
  const option = {
    tooltip: { show: true },
    series: [{
      type: 'wordCloud',
      shape: 'circle',
      left: 'center',
      top: 'center',
      width: '90%',
      height: '90%',
      right: null,
      bottom: null,
      sizeRange: [12, 60],
      rotationRange: [-90, 90],
      rotationStep: 45,
      gridSize: 8,
      drawOutOfBound: false,
      layoutAnimation: true,
      textStyle: {
        fontFamily: 'sans-serif',
        fontWeight: 'bold',
        color: () => {
          const colors = ['#3b82f6', '#22c55e', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899']
          return colors[Math.floor(Math.random() * colors.length)]
        }
      },
      data: data
    }]
  }
  
  chart.setOption(option)
}

const handleAddKeyword = async () => {
  if (!newKeyword.value.trim()) {
    ElMessage.warning('请输入关键词')
    return
  }
  
  try {
    await api.addKeyword(newKeyword.value, newCategory.value || null)
    await store.fetchKeywords()
    newKeyword.value = ''
    newCategory.value = ''
    ElMessage.success('添加成功')
  } catch (e) {
    ElMessage.error('添加失败')
  }
}

onMounted(async () => {
  await store.fetchKeywords()
  setTimeout(initWordcloud, 100)
})

watch(keywords, () => {
  initWordcloud()
})
</script>

<style scoped>
.keywords-page {
  max-width: 1400px;
}

.page-title {
  font-size: 24px;
  font-weight: 600;
  margin-bottom: 24px;
  color: #1f2937;
}

.add-keyword {
  display: flex;
  gap: 12px;
  margin-bottom: 24px;
}

.keywords-content {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
}

.wordcloud-card, .keywords-list-card {
  background: #fff;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}

.card-title {
  font-size: 16px;
  font-weight: 600;
  margin-bottom: 16px;
  color: #1f2937;
}

.wordcloud {
  height: 400px;
}

@media (max-width: 1024px) {
  .keywords-content {
    grid-template-columns: 1fr;
  }
}
</style>
