<template>
  <div class="bug-list-page">
    <div class="page-toolbar">
      <el-form :inline="true" :model="searchForm">
        <el-form-item label="项目">
          <el-select v-model="searchForm.project_id" placeholder="全部项目" clearable style="width: 180px;">
            <el-option
              v-for="project in projects"
              :key="project.id"
              :label="project.name"
              :value="project.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="全部状态" clearable style="width: 140px;">
            <el-option label="新建" value="open" />
            <el-option label="已指派" value="assigned" />
            <el-option label="进行中" value="in_progress" />
            <el-option label="已修复" value="fixed" />
            <el-option label="已验证" value="verified" />
            <el-option label="已关闭" value="closed" />
            <el-option label="重新打开" value="reopened" />
          </el-select>
        </el-form-item>
        <el-form-item label="关键词">
          <el-input
            v-model="searchForm.keyword"
            placeholder="搜索标题"
            clearable
            style="width: 200px;"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">
            <el-icon><Search /></el-icon>
            搜索
          </el-button>
        </el-form-item>
      </el-form>
      <el-button type="primary" @click="handleAdd">
        <el-icon><Plus /></el-icon>
        新建Bug
      </el-button>
    </div>

    <el-table :data="bugs" v-loading="loading" style="width: 100%">
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="title" label="标题" min-width="250">
        <template #default="{ row }">
          <el-link type="primary" @click="viewDetail(row.id)">{{ row.title }}</el-link>
        </template>
      </el-table-column>
      <el-table-column prop="status" label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="getStatusType(row.status)">{{ getStatusText(row.status) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="severity" label="严重程度" width="100">
        <template #default="{ row }">
          <el-tag :type="getSeverityType(row.severity)">{{ getSeverityText(row.severity) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="priority" label="优先级" width="100">
        <template #default="{ row }">
          <el-tag :type="getPriorityType(row.priority)">{{ getPriorityText(row.priority) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="created_by" label="创建人" width="100">
        <template #default="{ row }">
          {{ row.creator?.username || '-' }}
        </template>
      </el-table-column>
      <el-table-column prop="assigned_to" label="指派人" width="100">
        <template #default="{ row }">
          {{ row.assignee?.username || '-' }}
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="创建时间" width="160">
        <template #default="{ row }">
          {{ formatDate(row.created_at) }}
        </template>
      </el-table-column>
      <el-table-column label="操作" width="300" fixed="right">
        <template #default="{ row }">
          <el-button type="primary" link @click="handleEdit(row)">编辑</el-button>
          <el-button type="success" link @click="handleCopy(row)">复制</el-button>
          <el-dropdown @command="handleAction">
            <el-button type="primary" link>
              操作
              <el-icon><ArrowDown /></el-icon>
            </el-button>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item :command="{ action: 'assign', data: row }">指派</el-dropdown-item>
                <el-dropdown-item :command="{ action: 'fix', data: row }" v-if="['assigned', 'in_progress', 'reopened'].includes(row.status)">
                  标记修复
                </el-dropdown-item>
                <el-dropdown-item :command="{ action: 'close', data: row }" v-if="['fixed', 'verified'].includes(row.status)">
                  关闭
                </el-dropdown-item>
                <el-dropdown-item :command="{ action: 'reopen', data: row }" v-if="row.status === 'closed'">
                  重新打开
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </template>
      </el-table-column>
    </el-table>

    <el-pagination
      v-model:current-page="pagination.page"
      v-model:page-size="pagination.limit"
      :total="pagination.total"
      :page-sizes="[10, 20, 50, 100]"
      layout="total, sizes, prev, pager, next"
      style="margin-top: 16px; justify-content: flex-end;"
      @size-change="fetchBugs"
      @current-change="fetchBugs"
    />

    <el-dialog
      v-model="dialogVisible"
      :title="dialogTitle"
      width="700px"
      :close-on-click-modal="false"
    >
      <el-form :model="formData" :rules="formRules" ref="formRef" label-width="100px">
        <el-row :gutter="20">
          <el-col :span="24">
            <el-form-item label="标题" prop="title">
              <el-input v-model="formData.title" placeholder="请输入Bug标题" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="项目" prop="project_id">
              <el-select v-model="formData.project_id" placeholder="请选择项目" style="width: 100%;">
                <el-option
                  v-for="project in projects"
                  :key="project.id"
                  :label="project.name"
                  :value="project.id"
                />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="指派人" prop="assigned_to">
              <el-select v-model="formData.assigned_to" placeholder="请选择指派人" clearable style="width: 100%;">
                <el-option
                  v-for="user in users"
                  :key="user.id"
                  :label="user.full_name || user.username"
                  :value="user.id"
                />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="严重程度" prop="severity">
              <el-select v-model="formData.severity" style="width: 100%;">
                <el-option label="致命" value="critical" />
                <el-option label="严重" value="high" />
                <el-option label="一般" value="medium" />
                <el-option label="轻微" value="low" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="优先级" prop="priority">
              <el-select v-model="formData.priority" style="width: 100%;">
                <el-option label="紧急" value="urgent" />
                <el-option label="高" value="high" />
                <el-option label="中" value="medium" />
                <el-option label="低" value="low" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="状态" prop="status">
              <el-select v-model="formData.status" style="width: 100%;">
                <el-option label="新建" value="open" />
                <el-option label="已指派" value="assigned" />
                <el-option label="进行中" value="in_progress" />
                <el-option label="已修复" value="fixed" />
                <el-option label="已验证" value="verified" />
                <el-option label="已关闭" value="closed" />
                <el-option label="重新打开" value="reopened" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="24">
            <el-form-item label="描述" prop="description">
              <el-input
                v-model="formData.description"
                type="textarea"
                :rows="3"
                placeholder="请输入Bug描述"
              />
            </el-form-item>
          </el-col>
          <el-col :span="24">
            <el-form-item label="环境" prop="environment">
              <el-input v-model="formData.environment" placeholder="请输入测试环境（如：Windows 10, Chrome 120）" />
            </el-form-item>
          </el-col>
          <el-col :span="24">
            <el-form-item label="复现步骤" prop="steps_to_reproduce">
              <el-input
                v-model="formData.steps_to_reproduce"
                type="textarea"
                :rows="3"
                placeholder="请输入复现步骤"
              />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="预期结果" prop="expected_result">
              <el-input
                v-model="formData.expected_result"
                type="textarea"
                :rows="2"
                placeholder="请输入预期结果"
              />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="实际结果" prop="actual_result">
              <el-input
                v-model="formData.actual_result"
                type="textarea"
                :rows="2"
                placeholder="请输入实际结果"
              />
            </el-form-item>
          </el-col>
        </el-row>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitting">确定</el-button>
      </template>
    </el-dialog>

    <el-dialog
      v-model="assignDialogVisible"
      title="指派Bug"
      width="400px"
    >
      <el-form label-width="80px">
        <el-form-item label="指派人">
          <el-select v-model="assignToUser" placeholder="请选择指派人" style="width: 100%;">
            <el-option
              v-for="user in users"
              :key="user.id"
              :label="user.full_name || user.username"
              :value="user.id"
            />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="assignDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleAssignConfirm" :loading="assigning">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Plus, ArrowDown } from '@element-plus/icons-vue'
import { getBugs, createBug, updateBug, assignBug, fixBug, closeBug, reopenBug, copyBug } from '@/api/bug'
import { getProjects } from '@/api/project'
import { getUsers } from '@/api/user'

const router = useRouter()

const loading = ref(false)
const submitting = ref(false)
const assigning = ref(false)
const dialogVisible = ref(false)
const assignDialogVisible = ref(false)
const isEdit = ref(false)
const bugs = ref([])
const projects = ref([])
const users = ref([])
const currentBug = ref(null)
const assignToUser = ref(null)
const formRef = ref(null)

const searchForm = reactive({
  project_id: null,
  status: null,
  keyword: ''
})

const pagination = reactive({
  page: 1,
  limit: 10,
  total: 0
})

const formData = reactive({
  id: null,
  title: '',
  description: '',
  project_id: null,
  assigned_to: null,
  severity: 'medium',
  priority: 'medium',
  status: 'open',
  environment: '',
  steps_to_reproduce: '',
  expected_result: '',
  actual_result: ''
})

const formRules = {
  title: [{ required: true, message: '请输入标题', trigger: 'blur' }],
  project_id: [{ required: true, message: '请选择项目', trigger: 'change' }]
}

const dialogTitle = computed(() => isEdit.value ? '编辑Bug' : '新建Bug')

const fetchBugs = async () => {
  loading.value = true
  try {
    const params = {
      skip: (pagination.page - 1) * pagination.limit,
      limit: pagination.limit
    }
    if (searchForm.project_id) {
      params.project_id = searchForm.project_id
    }
    if (searchForm.status) {
      params.status = searchForm.status
    }
    if (searchForm.keyword && searchForm.keyword.trim()) {
      params.keyword = searchForm.keyword.trim()
    }
    const data = await getBugs(params)
    bugs.value = data
    pagination.total = data.length
  } catch (error) {
    console.error('获取Bug列表失败:', error)
  } finally {
    loading.value = false
  }
}

const fetchProjects = async () => {
  try {
    const data = await getProjects()
    projects.value = data
  } catch (error) {
    console.error('获取项目列表失败:', error)
  }
}

const fetchUsers = async () => {
  try {
    const data = await getUsers()
    users.value = data
  } catch (error) {
    console.error('获取用户列表失败:', error)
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

const getPriorityType = (priority) => {
  const typeMap = {
    urgent: 'danger',
    high: 'warning',
    medium: 'primary',
    low: 'info'
  }
  return typeMap[priority] || 'info'
}

const getPriorityText = (priority) => {
  const textMap = {
    urgent: '紧急',
    high: '高',
    medium: '中',
    low: '低'
  }
  return textMap[priority] || priority
}

const formatDate = (date) => {
  if (!date) return ''
  const d = new Date(date)
  return d.toLocaleString('zh-CN')
}

const viewDetail = (id) => {
  router.push(`/bugs/${id}`)
}

const handleSearch = () => {
  pagination.page = 1
  fetchBugs()
}

const resetForm = () => {
  formData.id = null
  formData.title = ''
  formData.description = ''
  formData.project_id = null
  formData.assigned_to = null
  formData.severity = 'medium'
  formData.priority = 'medium'
  formData.status = 'open'
  formData.environment = ''
  formData.steps_to_reproduce = ''
  formData.expected_result = ''
  formData.actual_result = ''
}

const handleAdd = () => {
  isEdit.value = false
  resetForm()
  dialogVisible.value = true
}

const handleEdit = (row) => {
  isEdit.value = true
  formData.id = row.id
  formData.title = row.title
  formData.description = row.description || ''
  formData.project_id = row.project_id
  formData.assigned_to = row.assigned_to
  formData.severity = row.severity
  formData.priority = row.priority
  formData.status = row.status
  formData.environment = row.environment || ''
  formData.steps_to_reproduce = row.steps_to_reproduce || ''
  formData.expected_result = row.expected_result || ''
  formData.actual_result = row.actual_result || ''
  dialogVisible.value = true
}

const handleCopy = (row) => {
  ElMessageBox.confirm(`确定要复制Bug "${row.title}" 吗？`, '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await copyBug(row.id)
      ElMessage.success('复制成功')
      fetchBugs()
    } catch (error) {
      ElMessage.error('复制失败')
    }
  }).catch(() => {})
}

const handleAction = ({ action, data }) => {
  currentBug.value = data
  
  if (action === 'assign') {
    assignToUser.value = data.assigned_to
    assignDialogVisible.value = true
  } else if (action === 'fix') {
    ElMessageBox.confirm('确定要标记此Bug为已修复吗？', '提示', {
      type: 'warning'
    }).then(async () => {
      try {
        await fixBug(data.id)
        ElMessage.success('操作成功')
        fetchBugs()
      } catch (error) {
        ElMessage.error('操作失败')
      }
    }).catch(() => {})
  } else if (action === 'close') {
    ElMessageBox.confirm('确定要关闭此Bug吗？', '提示', {
      type: 'warning'
    }).then(async () => {
      try {
        await closeBug(data.id)
        ElMessage.success('操作成功')
        fetchBugs()
      } catch (error) {
        ElMessage.error('操作失败')
      }
    }).catch(() => {})
  } else if (action === 'reopen') {
    ElMessageBox.confirm('确定要重新打开此Bug吗？', '提示', {
      type: 'warning'
    }).then(async () => {
      try {
        await reopenBug(data.id)
        ElMessage.success('操作成功')
        fetchBugs()
      } catch (error) {
        ElMessage.error('操作失败')
      }
    }).catch(() => {})
  }
}

const handleAssignConfirm = async () => {
  if (!assignToUser.value) {
    ElMessage.warning('请选择指派人')
    return
  }
  assigning.value = true
  try {
    await assignBug(currentBug.value.id, assignToUser.value)
    ElMessage.success('指派成功')
    assignDialogVisible.value = false
    fetchBugs()
  } catch (error) {
    ElMessage.error('指派失败')
  } finally {
    assigning.value = false
  }
}

const handleSubmit = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  submitting.value = true
  try {
    if (isEdit.value) {
      await updateBug(formData.id, formData)
      ElMessage.success('更新成功')
    } else {
      await createBug(formData)
      ElMessage.success('创建成功')
    }
    
    dialogVisible.value = false
    fetchBugs()
  } catch (error) {
    ElMessage.error(isEdit.value ? '更新失败' : '创建失败')
  } finally {
    submitting.value = false
  }
}

onMounted(() => {
  fetchBugs()
  fetchProjects()
  fetchUsers()
})
</script>

<style scoped>
.bug-list-page {
  background: #fff;
  padding: 20px;
  border-radius: 4px;
}

.page-toolbar {
  margin-bottom: 16px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
