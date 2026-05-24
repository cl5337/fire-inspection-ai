<template>
  <div class="conflict-detection">
    <el-card class="search-card">
      <template #header>
        <div class="card-header">
          <span>条文冲突检测</span>
          <el-tag size="small" type="info">智能分析</el-tag>
        </div>
      </template>

      <el-form :model="form" @submit.prevent="handleDetect">
        <el-form-item>
          <el-input
            v-model="form.query"
            type="textarea"
            :rows="4"
            placeholder="请输入您的问题，例如：石油化工企业与石油库在防火间距要求上是否存在冲突？"
            clearable
          />
        </el-form-item>

        <el-form-item>
          <el-button
            type="primary"
            :loading="loading"
            @click="handleDetect"
          >
            <el-icon><Warning /></el-icon>
            检测冲突
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 检测结果 -->
    <template v-if="result">
      <el-card class="result-card">
        <template #header>
          <div class="card-header">
            <span>冲突分析结果</span>
            <el-tag size="small" type="success">响应时间: {{ result.response_time_ms }}ms</el-tag>
          </div>
        </template>

        <div class="analysis-content" v-html="renderedAnalysis"></div>

        <el-divider />

        <div class="disclaimer">
          <el-alert
            :title="result.disclaimer"
            type="warning"
            :closable="false"
            show-icon
          />
        </div>
      </el-card>
    </template>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { marked } from 'marked'
import api from '@/api'

const form = ref({
  query: ''
})

const loading = ref(false)
const result = ref(null)

const renderedAnalysis = computed(() => {
  if (!result.value?.analysis) return ''
  return marked(result.value.analysis)
})

const handleDetect = async () => {
  if (!form.value.query.trim()) {
    ElMessage.warning('请输入查询内容')
    return
  }

  loading.value = true
  try {
    const data = await api.detectConflicts(form.value)
    result.value = data
  } catch (error) {
    ElMessage.error(error.message)
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.conflict-detection {
  max-width: 1200px;
  margin: 0 auto;
}

.search-card,
.result-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.analysis-content {
  line-height: 1.8;
  font-size: 15px;
}

.analysis-content :deep(h1),
.analysis-content :deep(h2),
.analysis-content :deep(h3) {
  margin-top: 24px;
  margin-bottom: 16px;
  color: #303133;
}

.analysis-content :deep(p) {
  margin: 12px 0;
}

.analysis-content :deep(ul),
.analysis-content :deep(ol) {
  padding-left: 24px;
}

.analysis-content :deep(li) {
  margin: 8px 0;
}

.analysis-content :deep(code) {
  background-color: #f5f7fa;
  padding: 2px 6px;
  border-radius: 3px;
  font-family: 'Courier New', monospace;
}

.analysis-content :deep(blockquote) {
  border-left: 4px solid #e6a23c;
  padding-left: 16px;
  margin: 16px 0;
  color: #606266;
}

.disclaimer {
  margin-top: 16px;
}
</style>
