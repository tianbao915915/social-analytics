<template>
  <div class="posts-page">
    <h2 class="page-title">舆情列表</h2>
    
    <!-- 筛选 -->
    <div class="filter-bar">
      <el-select v-model="filterSentiment" placeholder="情感筛选" clearable @change="handleFilter">
        <el-option label="全部" value="" />
        <el-option label="正面" value="positive" />
        <el-option label="中性" value="neutral" />
        <el-option label="负面" value="negative" />
      </el-select>
      
      <el-select v-model="filterSource" placeholder="来源筛选" clearable @change="handleFilter">
        <el-option label="全部" value="" />
        <el-option label="微博" value="微博" />
        <el-option label="知乎" value="知乎" />
        <el-option label="新闻网站" value="新闻网站" />
        <el-option label="小红书" value="小红书" />
        <el-option label="抖音" value="抖音" />
      </el-select>
    </div>
    
    <!-- 列表 -->
    <div class="posts-list">
      <el-table :data="posts" v-loading="loading" style="width: 100%">
        <el-table-column prop="title" label="标题" min-width="200">
          <template #default="{ row }">
            <router-link :to="`/posts/${row.id}`" class="post-link">{{ row.title }}</router-link>
          </template>
        </el-table-column>
        <el-table-column prop="source" label="来源" width="100" />
        <el-table-column label="情感" width="100">
          <template #default="{ row }">
            <el-tag :type="sentimentType(row.sentiment)">
              {{ sentimentLabel(row.sentiment) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="sentiment_score" label="情感分" width="80">
          <template #default="{ row }">
            {{ (row.sentiment_score * 100).toFixed(0) }}
          </template>
        </el-table-column>
        <el-table-column prop="likes" label="点赞" width="80" />
        <el-table-column prop="comments" label="评论" width="80" />
        <el-table-column prop="created_at" label="发布时间" width="180" />
      </el-table>
      
      <!-- 分页 -->
      <div class="pagination">
        <el-pagination
          v-model:current-page="currentPage"
          :page-size="20"
          :total="total"
          layout="total, prev, pager, next"
          @current-change="handlePageChange"
        />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useAppStore } from '../stores/app'

const store = useAppStore()

const filterSentiment = ref('')
const filterSource = ref('')
const currentPage = ref(1)
const total = ref(0)

const posts = computed(() => store.posts)
const loading = computed(() => store.loading)

const sentimentType = (sentiment) => {
  const map = { positive: 'success', neutral: 'info', negative: 'danger' }
  return map[sentiment] || 'info'
}

const sentimentLabel = (sentiment) => {
  const map = { positive: '正面', neutral: '中性', negative: '负面' }
  return map[sentiment] || sentiment
}

const fetchPosts = async () => {
  const params = { page: currentPage.value, page_size: 20 }
  if (filterSentiment.value) params.sentiment = filterSentiment.value
  if (filterSource.value) params.source = filterSource.value
  
  await store.fetchPosts(params)
}

const handleFilter = () => {
  currentPage.value = 1
  fetchPosts()
}

const handlePageChange = (page) => {
  currentPage.value = page
  fetchPosts()
}

onMounted(() => {
  fetchPosts()
})
</script>

<style scoped>
.posts-page {
  max-width: 1400px;
}

.page-title {
  font-size: 24px;
  font-weight: 600;
  margin-bottom: 24px;
  color: #1f2937;
}

.filter-bar {
  display: flex;
  gap: 12px;
  margin-bottom: 20px;
}

.posts-list {
  background: #fff;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}

.post-link {
  color: #3b82f6;
  text-decoration: none;
}

.post-link:hover {
  text-decoration: underline;
}

.pagination {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}
</style>
