<template>
  <div class="projects-page">
    <div class="page-toolbar">
      <el-input
        v-model="searchKeyword"
        placeholder="搜索项目名称或代码"
        style="width: 300px; margin-right: 16px;"
        clearable
        @keyup.enter="handleSearch"
        @clear="handleSearch"
      >
        <template #prefix>
          <el-icon><Search /></el-icon>
        </template>
      </el-input>
      <el-button type="primary" @click="handleSearch">
        <el-icon><Search /></el-icon>
        搜索
      </el-button>
      <el-button type="primary" @click="handleAdd">
        <el-icon><Plus /></el-icon>
        新增项目
      </el-button>
    </div>

    <el-table :data="projects" v-loading="loading" style="width: 100%">
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="name" label="项目名称" width="200" />
      <el-table-column prop="code" label="项目代码" width="120" />
      <el-table-column prop="description" label="描述" min-width="200" show-overflow-tooltip />
      <el-table-column prop="is_active" label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="row.is_active ? 'success' : 'danger'">
            {{ row.is_active ? '启用' : '禁用' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="创建时间" width="160">
        <template #default="{ row }">
          {{ formatDate(row.created_at) }}
        </template>
      </el-table-column>
      <el-table-column label="操作" width="260" fixed="right">
        <template #default="{ row }">
          <el-button type="primary" link @click="handleEdit(row)">编辑</el-button>
          <el-button type="success" link @click="handleModuleManage(row)">模块管理</el-button>
          <el-button type="danger" link @click="handleDelete(row)">删除</el-button>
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
      @size-change="fetchProjects"
      @current-change="fetchProjects"
    />

    <el-dialog
      v-model="dialogVisible"
      :title="dialogTitle"
      width="500px"
      :close-on-click-modal="false"
    >
      <el-form :model="formData" :rules="formRules" ref="formRef" label-width="80px">
        <el-form-item label="项目名称" prop="name">
          <el-input v-model="formData.name" placeholder="请输入项目名称" />
        </el-form-item>
        <el-form-item label="项目代码" prop="code">
          <el-input v-model="formData.code" :disabled="isEdit" placeholder="请输入项目代码（英文）" />
        </el-form-item>
        <el-form-item label="描述" prop="description">
          <el-input
            v-model="formData.description"
            type="textarea"
            :rows="3"
            placeholder="请输入项目描述"
          />
        </el-form-item>
        <el-form-item label="状态" prop="is_active">
          <el-radio-group v-model="formData.is_active">
            <el-radio :value="1">启用</el-radio>
            <el-radio :value="0">禁用</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitting">确定</el-button>
      </template>
    </el-dialog>

    <el-dialog
      v-model="moduleDialogVisible"
      :title="`「" + currentProject?.name + '」模块管理'"
      width="800px"
      :close-on-click-modal="false"
    >
      <div class="module-toolbar">
        <el-button type="primary" @click="handleAddModule">
          <el-icon><Plus /></el-icon>
          新增模块
        </el-button>
      </div>

      <el-table :data="modules" v-loading="moduleLoading" style="width: 100%; margin-top: 16px;">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="name" label="模块名称" width="200" />
        <el-table-column prop="description" label="描述" min-width="200" show-overflow-tooltip />
        <el-table-column prop="is_active" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.is_active ? 'success' : 'danger'">
              {{ row.is_active ? '启用' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="160">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleEditModule(row)">编辑</el-button>
            <el-button type="danger" link @click="handleDeleteModule(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-dialog>

    <el-dialog
      v-model="moduleFormVisible"
      :title="moduleDialogTitle"
      width="500px"
      :close-on-click-modal="false"
    >
      <el-form :model="moduleFormData" :rules="moduleFormRules" ref="moduleFormRef" label-width="80px">
        <el-form-item label="模块名称" prop="name">
          <el-input v-model="moduleFormData.name" placeholder="请输入模块名称" />
        </el-form-item>
        <el-form-item label="描述" prop="description">
          <el-input
            v-model="moduleFormData.description"
            type="textarea"
            :rows="3"
            placeholder="请输入模块描述"
          />
        </el-form-item>
        <el-form-item label="状态" prop="is_active">
          <el-radio-group v-model="moduleFormData.is_active">
            <el-radio :value="1">启用</el-radio>
            <el-radio :value="0">禁用</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="moduleFormVisible = false">取消</el-button>
        <el-button type="primary" @click="handleModuleSubmit" :loading="moduleSubmitting">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Plus } from '@element-plus/icons-vue'
import { getProjects, createProject, updateProject, deleteProject, getModules, createModule, updateModule, deleteModule } from '@/api/project'

const loading = ref(false)
const submitting = ref(false)
const dialogVisible = ref(false)
const isEdit = ref(false)
const projects = ref([])
const searchKeyword = ref('')
const formRef = ref(null)

const moduleLoading = ref(false)
const moduleSubmitting = ref(false)
const moduleDialogVisible = ref(false)
const moduleFormVisible = ref(false)
const isModuleEdit = ref(false)
const modules = ref([])
const currentProject = ref(null)
const moduleFormRef = ref(null)

const pagination = reactive({
  page: 1,
  limit: 10,
  total: 0
})

const formData = reactive({
  id: null,
  name: '',
  code: '',
  description: '',
  is_active: 1
})

const moduleFormData = reactive({
  id: null,
  name: '',
  description: '',
  project_id: null,
  is_active: 1
})

const formRules = {
  name: [{ required: true, message: '请输入项目名称', trigger: 'blur' }],
  code: [{ required: true, message: '请输入项目代码', trigger: 'blur' }]
}

const moduleFormRules = {
  name: [{ required: true, message: '请输入模块名称', trigger: 'blur' }]
}

const dialogTitle = computed(() => isEdit.value ? '编辑项目' : '新增项目')
const moduleDialogTitle = computed(() => isModuleEdit.value ? '编辑模块' : '新增模块')

const fetchProjects = async () => {
  loading.value = true
  try {
    const params = {
      skip: (pagination.page - 1) * pagination.limit,
      limit: pagination.limit
    }
    const data = await getProjects(params)
    projects.value = data
    pagination.total = data.length
  } catch (error) {
    console.error('获取项目列表失败:', error)
  } finally {
    loading.value = false
  }
}

const fetchModules = async () => {
  if (!currentProject.value) return
  moduleLoading.value = true
  try {
    const data = await getModules(currentProject.value.id)
    modules.value = data
  } catch (error) {
    console.error('获取模块列表失败:', error)
  } finally {
    moduleLoading.value = false
  }
}

const formatDate = (date) => {
  if (!date) return ''
  const d = new Date(date)
  return d.toLocaleString('zh-CN')
}

const handleSearch = () => {
  pagination.page = 1
  fetchProjects()
}

const resetForm = () => {
  formData.id = null
  formData.name = ''
  formData.code = ''
  formData.description = ''
  formData.is_active = 1
}

const resetModuleForm = () => {
  moduleFormData.id = null
  moduleFormData.name = ''
  moduleFormData.description = ''
  moduleFormData.project_id = null
  moduleFormData.is_active = 1
}

const handleAdd = () => {
  isEdit.value = false
  resetForm()
  dialogVisible.value = true
}

const handleEdit = (row) => {
  isEdit.value = true
  formData.id = row.id
  formData.name = row.name
  formData.code = row.code
  formData.description = row.description || ''
  formData.is_active = row.is_active
  dialogVisible.value = true
}

const handleDelete = (row) => {
  ElMessageBox.confirm(`确定要删除项目 "${row.name}" 吗？`, '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await deleteProject(row.id)
      ElMessage.success('删除成功')
      fetchProjects()
    } catch (error) {
      ElMessage.error('删除失败')
    }
  }).catch(() => {})
}

const handleSubmit = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  submitting.value = true
  try {
    if (isEdit.value) {
      await updateProject(formData.id, formData)
      ElMessage.success('更新成功')
    } else {
      await createProject(formData)
      ElMessage.success('创建成功')
    }
    
    dialogVisible.value = false
    fetchProjects()
  } catch (error) {
    ElMessage.error(isEdit.value ? '更新失败' : '创建失败')
  } finally {
    submitting.value = false
  }
}

const handleModuleManage = (row) => {
  currentProject.value = row
  modules.value = []
  moduleDialogVisible.value = true
  fetchModules()
}

const handleAddModule = () => {
  isModuleEdit.value = false
  resetModuleForm()
  moduleFormData.project_id = currentProject.value.id
  moduleFormVisible.value = true
}

const handleEditModule = (row) => {
  isModuleEdit.value = true
  moduleFormData.id = row.id
  moduleFormData.name = row.name
  moduleFormData.description = row.description || ''
  moduleFormData.project_id = row.project_id
  moduleFormData.is_active = row.is_active
  moduleFormVisible.value = true
}

const handleDeleteModule = (row) => {
  ElMessageBox.confirm(`确定要删除模块 "${row.name}" 吗？`, '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await deleteModule(row.id)
      ElMessage.success('删除成功')
      fetchModules()
    } catch (error) {
      ElMessage.error('删除失败')
    }
  }).catch(() => {})
}

const handleModuleSubmit = async () => {
  const valid = await moduleFormRef.value.validate().catch(() => false)
  if (!valid) return

  moduleSubmitting.value = true
  try {
    if (isModuleEdit.value) {
      await updateModule(moduleFormData.id, moduleFormData)
      ElMessage.success('更新成功')
    } else {
      await createModule(moduleFormData.project_id, moduleFormData)
      ElMessage.success('创建成功')
    }
    
    moduleFormVisible.value = false
    fetchModules()
  } catch (error) {
    ElMessage.error(isModuleEdit.value ? '更新失败' : '创建失败')
  } finally {
    moduleSubmitting.value = false
  }
}

onMounted(() => {
  fetchProjects()
})
</script>

<style scoped>
.projects-page {
  background: #fff;
  padding: 20px;
  border-radius: 4px;
}

.page-toolbar {
  margin-bottom: 16px;
  display: flex;
  align-items: center;
}

.module-toolbar {
  display: flex;
  justify-content: flex-end;
}
</style>
