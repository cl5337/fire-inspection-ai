<template>
  <div class="inspection-report">
    <el-card class="form-card">
      <template #header>
        <div class="card-header">
          <span>审验报告辅助生成</span>
          <el-tag size="small" type="info">AI辅助生成</el-tag>
        </div>
      </template>

      <el-form :model="form" label-width="120px">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="项目名称" required>
              <el-input
                v-model="form.project_name"
                placeholder="请输入项目名称"
              />
            </el-form-item>
          </el-col>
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
        </el-row>

        <el-form-item label="火灾危险性" required>
          <el-select
            v-model="form.fire_risk_category"
            placeholder="请选择火灾危险性类别"
            style="width: 200px"
          >
            <el-option label="甲类" value="甲类" />
            <el-option label="乙类" value="乙类" />
            <el-option label="丙类" value="丙类" />
            <el-option label="丁类" value="丁类" />
            <el-option label="戊类" value="戊类" />
          </el-select>
        </el-form-item>
      </el-form>

      <el-divider>查验记录</el-divider>

      <div class="inspection-items">
        <el-card
          v-for="(item, index) in inspectionItems"
          :key="index"
          class="inspection-item"
          shadow="hover"
        >
          <template #header>
            <div class="item-header">
              <span>查验项 {{ index + 1 }}</span>
              <el-button
                type="danger"
                size="small"
                circle
                @click="removeItem(index)"
              >
                <el-icon><Delete /></el-icon>
              </el-button>
            </div>
          </template>

          <el-form :model="item" label-width="100px">
            <el-form-item label="查验维度">
              <el-select v-model="item.dimension" placeholder="选择维度">
                <el-option label="火灾危险性确认" value="火灾危险性确认" />
                <el-option label="总平面与防火间距" value="总平面与防火间距" />
                <el-option label="消防设施功能性查验" value="消防设施功能性查验" />
                <el-option label="电气防爆与防雷" value="电气防爆与防雷" />
                <el-option label="施工验收资料" value="施工验收资料" />
              </el-select>
            </el-form-item>

            <el-form-item label="查验项名称">
              <el-input v-model="item.name" placeholder="如：消防水源" />
            </el-form-item>

            <el-form-item label="查验结果">
              <el-radio-group v-model="item.result">
                <el-radio label="通过">通过</el-radio>
                <el-radio label="不通过">不通过</el-radio>
                <el-radio label="不适用">不适用</el-radio>
              </el-radio-group>
            </el-form-item>

            <el-form-item label="备注">
              <el-input
                v-model="item.remark"
                type="textarea"
                :rows="2"
                placeholder="记录查验详情或存在问题"
              />
            </el-form-item>
          </el-form>
        </el-card>

        <el-button
          type="primary"
          plain
          class="add-item-btn"
          @click="addItem"
        >
          <el-icon><Plus /></el-icon>
          添加查验项
        </el-button>
      </div>

      <el-divider />

      <el-form-item>
        <el-button
          type="primary"
          :loading="loading"
          @click="handleGenerate"
        >
          <el-icon><Document /></el-icon>
          生成审验报告
        </el-button>
      </el-form-item>
    </el-card>

    <!-- 生成结果 -->
    <template v-if="result">
      <el-card class="result-card">
        <template #header>
          <div class="card-header">
            <span>审验意见书初稿</span>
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
                导出报告
              </el-button>
            </div>
          </div>
        </template>

        <div class="report-content" v-html="renderedReport"></div>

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
  project_name: '',
  building_type: '',
  fire_risk_category: ''
})

const inspectionItems = ref([
  {
    dimension: '',
    name: '',
    result: '通过',
    remark: ''
  }
])

const loading = ref(false)
const result = ref(null)

const renderedReport = computed(() => {
  if (!result.value?.report_content) return ''
  return marked(result.value.report_content)
})

const addItem = () => {
  inspectionItems.value.push({
    dimension: '',
    name: '',
    result: '通过',
    remark: ''
  })
}

const removeItem = (index) => {
  if (inspectionItems.value.length === 1) {
    ElMessage.warning('至少保留一个查验项')
    return
  }
  inspectionItems.value.splice(index, 1)
}

const handleGenerate = async () => {
  if (!form.value.project_name || !form.value.building_type || !form.value.fire_risk_category) {
    ElMessage.warning('请填写项目基本信息')
    return
  }

  if (inspectionItems.value.some(item => !item.dimension || !item.name)) {
    ElMessage.warning('请完善查验项信息')
    return
  }

  loading.value = true
  try {
    const data = await api.generateInspectionReport({
      ...form.value,
      inspection_records: inspectionItems.value
    })
    result.value = data
    ElMessage.success('审验报告生成成功')
  } catch (error) {
    ElMessage.error(error.message)
  } finally {
    loading.value = false
  }
}

const handleExport = () => {
  if (!result.value?.report_content) return

  const blob = new Blob([result.value.report_content], { type: 'text/markdown' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = `审验报告_${form.value.project_name}_${new Date().toISOString().split('T')[0]}.md`
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  URL.revokeObjectURL(url)

  ElMessage.success('报告已导出')
}
</script>

<style scoped>
.inspection-report {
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

.inspection-items {
  margin: 20px 0;
}

.inspection-item {
  margin-bottom: 16px;
}

.item-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.add-item-btn {
  width: 100%;
  margin-top: 8px;
}

.mr-2 {
  margin-right: 8px;
}

.report-content {
  line-height: 1.8;
  font-size: 15px;
}

.report-content :deep(h1),
.report-content :deep(h2),
.report-content :deep(h3) {
  margin-top: 24px;
  margin-bottom: 16px;
  color: #303133;
}

.report-content :deep(p) {
  margin: 12px 0;
}

.report-content :deep(ul),
.report-content :deep(ol) {
  padding-left: 24px;
}

.report-content :deep(li) {
  margin: 8px 0;
}

.disclaimer {
  margin-top: 16px;
}
</style>
