<template>
  <div class="clause-search">
    <el-card class="search-card">
      <template #header>
        <div class="card-header">
          <span>条文语义检索</span>
          <el-tag size="small" type="info">基于RAG技术</el-tag>
        </div>
      </template>

      <el-form :model="form" @submit.prevent="handleSearch">
        <el-form-item>
          <el-input
            v-model="form.query"
            type="textarea"
            :rows="3"
            placeholder="请输入您的问题，例如：石油化工企业装置内的防火间距要求"
            clearable
          />
        </el-form-item>

        <el-form-item>
          <el-select
            v-model="form.code_id"
            placeholder="选择规范（可选）"
            clearable
            style="width: 200px"
          >
            <el-option label="全部规范" value="" />
            <el-option label="GB 50160 石油化工企业设计防火标准" value="GB50160" />
            <el-option label="GB 50074 石油库设计规范" value="GB50074" />
            <el-option label="GB 50016 建筑设计防火规范" value="GB50016" />
          </el-select>

          <el-button
            type="primary"
            :loading="loading"
            @click="handleSearch"
            style="margin-left: 16px"
          >
            <el-icon><Search /></el-icon>
            检索条文
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 检索结果 -->
    <template v-if="result">
      <el-card class="result-card">
        <template #header>
          <div class="card-header">
            <span>智能回答</span>
            <el-tag size="small" type="success">响应时间: {{ result.response_time_ms }}ms</el-tag>
          </div>
        </template>

        <div class="answer-content" v-html="renderedAnswer"></div>

        <el-divider />

        <div class="disclaimer">
          <el-alert
            title="免责声明"
            type="warning"
            :closable="false"
            show-icon
          >
            <p>本系统输出结果仅供技术参考，不替代专业审验人员的最终判断，不提供法律层面的责任判定。</p>
          </el-alert>
        </div>
      </el-card>

      <!-- 相关条文 -->
      <el-card class="clauses-card">
        <template #header>
          <div class="card-header">
            <span>相关条文</span>
            <span class="sub-title">共找到 {{ result.results.length }} 条相关条文</span>
          </div>
        </template>

        <el-collapse>
          <el-collapse-item
            v-for="(item, index) in result.results"
            :key="item.clause_id"
            :title="`${item.code_id} ${item.clause_no} ${item.clause_title}`"
            :name="index"
          >
            <div class="clause-item">
              <div class="clause-header">
                <el-tag v-if="item.clause_type" :type="getClauseTypeTag(item.clause_type)">
                  {{ item.clause_type }}
                </el-tag>
                <span class="clause-name">{{ item.code_name }}</span>
                <span class="clause-score">相关度: {{ (item.score * 100).toFixed(1) }}%</span>
              </div>
              <div class="clause-text">{{ item.clause_text }}</div>
            </div>
          </el-collapse-item>
        </el-collapse>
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
  query: '',
  code_id: '',
  top_k: 5
})

const loading = ref(false)
const result = ref(null)

const renderedAnswer = computed(() => {
  if (!result.value?.answer) return ''
  return marked(result.value.answer)
})

const getClauseTypeTag = (type) => {
  const typeMap = {
    '强制性': 'danger',
    '推荐性': 'warning',
    '说明性': 'info'
  }
  return typeMap[type] || 'info'
}

const handleSearch = async () => {
  if (!form.value.query.trim()) {
    ElMessage.warning('请输入查询内容')
    return
  }

  loading.value = true
  try {
    const data = await api.searchClauses(form.value)
    result.value = data
  } catch (error) {
    ElMessage.error(error.message)
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.clause-search {
  max-width: 1200px;
  margin: 0 auto;
}

.search-card,
.result-card,
.clauses-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.sub-title {
  font-size: 14px;
  color: #909399;
}

.answer-content {
  line-height: 1.8;
  font-size: 15px;
}

.answer-content :deep(p) {
  margin: 12px 0;
}

.answer-content :deep(ul),
.answer-content :deep(ol) {
  padding-left: 24px;
}

.answer-content :deep(li) {
  margin: 8px 0;
}

.answer-content :deep(code) {
  background-color: #f5f7fa;
  padding: 2px 6px;
  border-radius: 3px;
  font-family: 'Courier New', monospace;
}

.disclaimer {
  margin-top: 16px;
}

.clause-item {
  padding: 12px;
  background-color: #f5f7fa;
  border-radius: 4px;
}

.clause-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}

.clause-name {
  font-weight: 500;
  color: #303133;
}

.clause-score {
  margin-left: auto;
  font-size: 13px;
  color: #67c23a;
}

.clause-text {
  line-height: 1.6;
  color: #606266;
  white-space: pre-wrap;
}
</style>
