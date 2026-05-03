<template>
  <div class="bug-stats-page">
    <div class="page-toolbar">
      <el-form :inline="true" :model="filterForm">
        <el-form-item label="项目">
          <el-select v-model="filterForm.project_id" placeholder="全部项目" clearable style="width: 200px;">
            <el-option
              v-for="project in projects"
              :key="project.id"
              :label="project.name"
              :value="project.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="fetchStats">
            <el-icon><Search /></el-icon>
            查询
          </el-button>
        </el-form-item>
      </el-form>

      <div class="display-options">
        <span class="label">显示统计：</span>
        <el-checkbox v-model="displayOptions.status">按状态</el-checkbox>
        <el-checkbox v-model="displayOptions.severity">按严重程度</el-checkbox>
        <el-checkbox v-model="displayOptions.assignee">按指派人</el-checkbox>
        <el-checkbox v-model="displayOptions.module">按模块</el-checkbox>
        <el-checkbox v-model="displayOptions.creator">按创建人</el-checkbox>
      </div>
    </div>

    <div class="stats-grid" v-loading="loading">
      <el-card v-if="displayOptions.status" class="stats-card">
        <template #header>
          <div class="card-header">
            <span>按状态统计</span>
          </div>
        </template>
        <el-table :data="stats.by_status" style="width: 100%">
          <el-table-column prop="status" label="状态" width="120">
            <template #default="{ row }">
              <el-tag :type="getStatusType(row.status)">{{ getStatusText(row.status) }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="count" label="数量" width="100" />
          <el-table-column label="占比" width="120">
            <template #default="{ row }">
              <el-progress 
                :percentage="getPercentage(row.count, totalByStatus)" 
                :stroke-width="10"
              />
            </template>
          </el-table-column>
        </el-table>
      </el-card>

      <el-card v-if="displayOptions.severity" class="stats-card">
        <template #header>
          <div class="card-header">
            <span>按严重程度统计</span>
          </div>
        </template>
        <el-table :data="stats.by_severity" style="width: 100%">
          <el-table-column prop="severity" label="严重程度" width="120">
            <template #default="{ row }">
              <el-tag :type="getSeverityType(row.severity)">{{ getSeverityText(row.severity) }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="count" label="数量" width="100" />
          <el-table-column label="占比" width="120">
            <template #default="{ row }">
              <el-progress 
                :percentage="getPercentage(row.count, totalBySeverity)" 
                :stroke-width="10"
              />
            </template>
          </el-table-column>
        </el-table>
      </el-card>

      <el-card v-if="displayOptions.assignee" class="stats-card">
        <template #header>
          <div class="card-header">
            <span>按指派人统计</span>
          </div>
        </template>
        <el-table :data="stats.by_assignee" style="width: 100%">
          <el-table-column prop="username" label="用户名" width="120" />
          <el-table-column prop="full_name" label="姓名" width="120" />
          <el-table-column prop="count" label="数量" width="100" />
          <el-table-column label="占比" width="120">
            <template #default="{ row }">
              <el-progress 
                :percentage="getPercentage(row.count, totalByAssignee)" 
                :stroke-width="10"
              />
            </template>
          </el-table-column>
        </el-table>
      </el-card>

      <el-card v-if="displayOptions.module" class="stats-card">
        <template #header>
          <div class="card-header">
            <span>按模块统计</span>
          </div>
        </template>
        <el-table :data="stats.by_module" style="width: 100%">
          <el-table-column prop="name" label="模块名称" width="200" />
          <el-table-column prop="count" label="数量" width="100" />
          <el-table-column label="占比" width="120">
            <template #default="{ row }">
              <el-progress 
                :percentage="getPercentage(row.count, totalByModule)" 
                :stroke-width="10"
              />
            </template>
          </el-table-column>
        </el-table>
      </el-card>

      <el-card v-if="displayOptions.creator" class="stats-card">
        <template #header>
          <div class="card-header">
            <span>按创建人统计</span>
          </div>
        </template>
        <el-table :data="stats.by_creator" style="width: 100%">
          <el-table-column prop="username" label="用户名" width="120" />
          <el-table-column prop="full_name" label="姓名" width="120" />
          <el-table-column prop="count" label="数量" width="100" />
          <el-table-column label="占比" width="120">
            <template #default="{ row }">
              <el-progress 
                :percentage="getPercentage(row.count, totalByCreator)" 
                :stroke-width="10"
              />
            </template>
          </el-table-column>
        </el-table>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Search } from '@element-plus/icons-vue'
import { getAllStats } from '@/api/bug'
import { getProjects } from '@/api/project'

const loading = ref(false)
const projects = ref([])

const filterForm = reactive({
  project_id: null
})

const displayOptions = reactive({
  status: true,
  severity: true,
  assignee: true,
  module: true,
  creator: true
})

const stats = reactive({
  by_status: [],
  by_severity: [],
  by_assignee: [],
  by_module: [],
  by_creator: []
})

const totalByStatus = computed(() => {
  return stats.by_status.reduce((sum, item) => sum + item.count, 0)
})

const totalBySeverity = computed(() => {
  return stats.by_severity.reduce((sum, item) => sum + item.count, 0)
})

const totalByAssignee = computed(() => {
  return stats.by_assignee.reduce((sum, item) => sum + item.count, 0)
})

const totalByModule = computed(() => {
  return stats.by_module.reduce((sum, item) => sum + item.count, 0)
})

const totalByCreator = computed(() => {
  return stats.by_creator.reduce((sum, item) => sum + item.count, 0)
})

const fetchProjects = async () => {
  try {
    const data = await getProjects()
    projects.value = data
  } catch (error) {
    console.error('获取项目列表失败:', error)
  }
}

const fetchStats = async () => {
  loading.value = true
  try {
    const params = {}
    if (filterForm.project_id) {
      params.project_id = filterForm.project_id
    }
    const data = await getAllStats(params)
    stats.by_status = data.by_status || []
    stats.by_severity = data.by_severity || []
    stats.by_assignee = data.by_assignee || []
    stats.by_module = data.by_module || []
    stats.by_creator = data.by_creator || []
  } catch (error) {
    console.error('获取统计数据失败:', error)
    ElMessage.error('获取统计数据失败')
  } finally {
    loading.value = false
  }
}

const getPercentage = (count, total) => {
  if (total === 0) return 0
  return Math.round((count / total) * 100)
}

const getStatusType = (status) => {
  const typeMap = {
    open: 'warning',
    assigned: 'primary',
    in_progress: 'info',
    fixed: 'success',
    verified: 'success',
    closed: 'info',
    reopened: 'warning'
  }
  return typeMap[status] || 'info'
}

const getStatusText = (status) => {
  const textMap = {
    open: '新建',
    assigned: '已指派',
    in_progress: '进行中',
    fixed: '已修复',
    verified: '已验证',
    closed: '已关闭',
    reopened: '重新打开'
  }
  return textMap[status] || status
}

const getSeverityType = (severity) => {
  const typeMap = {
    critical: 'danger',
    high: 'warning',
    medium: 'primary',
    low: 'info'
  }
  return typeMap[severity] || 'info'
}

const getSeverityText = (severity) => {
  const textMap = {
    critical: '致命',
    high: '严重',
    medium: '一般',
    low: '轻微'
  }
  return textMap[severity] || severity
}

onMounted(() => {
  fetchProjects()
  fetchStats()
})
</script>

<style scoped>
.bug-stats-page {
  background: #fff;
  padding: 20px;
  border-radius: 4px;
}

.page-toolbar {
  margin-bottom: 20px;
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  flex-wrap: wrap;
  gap: 16px;
}

.display-options {
  display: flex;
  align-items: center;
  gap: 16px;
}

.display-options .label {
  color: #606266;
  font-size: 14px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
  gap: 20px;
}

.stats-card {
  min-width: 400px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
