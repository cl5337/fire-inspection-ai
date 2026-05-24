<template>
  <div class="inspection-list">
    <el-card class="form-card">
      <template #header>
        <div class="card-header">
          <span>场景化查验清单生成</span>
          <el-tag size="small" type="info">AI辅助生成</el-tag>
        </div>
      </template>

      <el-form :model="form" label-width="120px" @submit.prevent="handleGenerate">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="建筑类型" required>
              <el-select
                v-model="form.building_type"
                placeholder="请选择建筑类型"
                style="width: 100%"
              >
                <el-option label="石油化工工厂" value="石油化工工厂" />
                <el-option label="石油库" value="石油库" />
                <el-option label="民用建筑" value="民用建筑" />
                <el-option label="厂房" value="厂房" />
                <el-option label="仓库" value="仓库" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="火灾危险性" required>
              <el-select
                v-model="form.fire_risk_category"
                placeholder="请选择火灾危险性类别"
                style="width: 100%"
              >
                <el-option label="甲类" value="甲类" />
                <el-option label="乙类" value="乙类" />
                <el-option label="丙类" value="丙类" />
                <el-option label="丁类" value="丁类" />
                <el-option label="戊类" value="戊类" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="主要装置类型">
              <el-input
                v-model="form.equipment_type"
                placeholder="如：常减压装置、催化裂化装置"
              />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="储罐容积">
              <el-input
                v-model="form.tank_volume"
                placeholder="如：1000m³"
              />
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item label="消防设施配置">
          <el-input
            v-model="form.fire_facilities"
            type="textarea"
            :rows="2"
            placeholder="描述消防设施配置情况，如：消火栓系统、自动喷水灭火系统、泡沫灭火系统等"
          />
        </el-form-item>

        <el-form-item>
          <el-button
            type="primary"
            :loading="loading"
            @click="handleGenerate"
          >
            <el-icon><List /></el-icon>
            生成查验清单
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 生成结果 -->
    <template v-if="result">
      <el-card class="result-card">
        <template #header>
          <div class="card-header">
            <span>查验清单</span>
            <div>
              <el-tag size="small" type="success" class="mr-2">
                响应时间: {{ result.response_time_ms }}ms
              </el-tag>
              <el-button
                type="primary"
                size="small"
                @click="handleExport"
              >
                <el-icon><Download /></el-icon>
                导出清单
              </el-button>
            </div>
          </div>
        </template>

        <div class="checklist-content" v-html="renderedChecklist"></div>

        <el-divider />

        <div class="disclaimer">
          <el-alert
            title="使用说明"
            type="info"
            :closable="false"
            show-icon
          >
            <p>本清单由AI辅助生成，请根据实际工程情况进行调整和补充。每个查验项需在施工现场逐项核实。</p>
          </el-alert>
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
  building_type: '',
  fire_risk_category: '',
  equipment_type: '',
  tank_volume: '',
  fire_facilities: ''
})

const loading = ref(false)
const result = ref(null)

const renderedChecklist = computed(() => {
  if (!result.value?.checklist) return ''
  return marked(result.value.checklist)
})

const handleGenerate = async () => {
  if (!form.value.building_type || !form.value.fire_risk_category) {
    ElMessage.warning('请填写必填项')
    return
  }

  loading.value = true
  try {
    const data = await api.generateInspectionList(form.value)
    result.value = data
    ElMessage.success('查验清单生成成功')
  } catch (error) {
    ElMessage.error(error.message)
  } finally {
    loading.value = false
  }
}

const handleExport = () => {
  if (!result.value?.checklist) return

  const blob = new Blob([result.value.checklist], { type: 'text/markdown' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = `查验清单_${form.value.building_type}_${new Date().toISOString().split('T')[0]}.md`
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  URL.revokeObjectURL(url)

  ElMessage.success('清单已导出')
}
</script>

<style scoped>
.inspection-list {
  max-width: 1200px;
  margin: 0 auto;
}

.form-card,
.result-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.mr-2 {
  margin-right: 8px;
}

.checklist-content {
  line-height: 1.8;
  font-size: 15px;
}

.checklist-content :deep(h1),
.checklist-content :deep(h2),
.checklist-content :deep(h3) {
  margin-top: 24px;
  margin-bottom: 16px;
  color: #303133;
}

.checklist-content :deep(table) {
  width: 100%;
  border-collapse: collapse;
  margin: 16px 0;
}

.checklist-content :deep(th),
.checklist-content :deep(td) {
  border: 1px solid #dcdfe6;
  padding: 12px;
  text-align: left;
}

.checklist-content :deep(th) {
  background-color: #f5f7fa;
  font-weight: 600;
}

.checklist-content :deep(ul),
.checklist-content :deep(ol) {
  padding-left: 24px;
}

.checklist-content :deep(li) {
  margin: 8px 0;
}

.disclaimer {
  margin-top: 16px;
}
</style>
