<template>
  <div class="dashboard">
    <el-row :gutter="20" class="stats-row">
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon" style="background: #409EFF;">
              <el-icon><Warning /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.totalBugs }}</div>
              <div class="stat-label">总Bug数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon" style="background: #E6A23C;">
              <el-icon><Clock /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.openBugs }}</div>
              <div class="stat-label">待处理</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon" style="background: #67C23A;">
              <el-icon><Check /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.fixedBugs }}</div>
              <div class="stat-label">已修复</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon" style="background: #909399;">
              <el-icon><Close /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.closedBugs }}</div>
              <div class="stat-label">已关闭</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="content-row">
      <el-col :span="16">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>最近Bug</span>
              <el-button type="primary" link @click="goToBugs">查看全部</el-button>
            </div>
          </template>
          <el-table :data="recentBugs" style="width: 100%" v-loading="loading">
            <el-table-column prop="title" label="标题" min-width="200">
              <template #default="{ row }">
                <el-link type="primary" @click="viewBug(row.id)">{{ row.title }}</el-link>
              </template>
            </el-table-column>
            <el-table-column prop="status" label="状态" width="120">
              <template #default="{ row }">
                <el-tag :type="getStatusType(row.status)">{{ getStatusText(row.status) }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="severity" label="严重程度" width="100">
              <template #default="{ row }">
                <el-tag :type="getSeverityType(row.severity)">{{ getSeverityText(row.severity) }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="created_at" label="创建时间" width="160">
              <template #default="{ row }">
                {{ formatDate(row.created_at) }}
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card>
          <template #header>
            <span>快捷操作</span>
          </template>
          <div class="quick-actions">
            <el-button type="primary" size="large" @click="createBug" class="action-btn">
              <el-icon><Plus /></el-icon>
              新建Bug
            </el-button>
            <el-button size="large" @click="goToProjects" class="action-btn">
              <el-icon><FolderOpened /></el-icon>
              项目管理
            </el-button>
            <el-button size="large" @click="goToUsers" class="action-btn">
              <el-icon><User /></el-icon>
              用户管理
            </el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getBugs } from '@/api/bug'
import { Warning, Clock, Check, Close, Plus, FolderOpened, User } from '@element-plus/icons-vue'

const router = useRouter()

const loading = ref(false)
const recentBugs = ref([])
const stats = ref({
  totalBugs: 0,
  openBugs: 0,
  fixedBugs: 0,
  closedBugs: 0
})

const fetchData = async () => {
  loading.value = true
  try {
    const data = await getBugs({ limit: 10 })
    recentBugs.value = data
    
    stats.value.totalBugs = data.length
    stats.value.openBugs = data.filter(b => ['open', 'assigned', 'in_progress'].includes(b.status)).length
    stats.value.fixedBugs = data.filter(b => b.status === 'fixed').length
    stats.value.closedBugs = data.filter(b => b.status === 'closed').length
  } catch (error) {
    console.error('获取数据失败:', error)
  } finally {
    loading.value = false
  }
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

const formatDate = (date) => {
  if (!date) return ''
  const d = new Date(date)
  return d.toLocaleString('zh-CN')
}

const viewBug = (id) => {
  router.push(`/bugs/${id}`)
}

const goToBugs = () => {
  router.push('/bugs')
}

const createBug = () => {
  router.push('/bugs')
}

const goToProjects = () => {
  router.push('/projects')
}

const goToUsers = () => {
  router.push('/users')
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.dashboard {
  padding: 0;
}

.stats-row {
  margin-bottom: 20px;
}

.stat-card {
  padding: 20px;
}

.stat-content {
  display: flex;
  align-items: center;
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-size: 28px;
  margin-right: 20px;
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 28px;
  font-weight: bold;
  color: #333;
}

.stat-label {
  font-size: 14px;
  color: #999;
  margin-top: 4px;
}

.content-row {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.quick-actions {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.action-btn {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
}
</style>
