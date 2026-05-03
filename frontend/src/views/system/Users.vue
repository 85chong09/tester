<template>
  <div class="users-page">
    <div class="page-toolbar">
      <el-input
        v-model="searchKeyword"
        placeholder="搜索用户名或邮箱"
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
        新增用户
      </el-button>
    </div>

    <el-table :data="users" v-loading="loading" style="width: 100%">
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="username" label="用户名" width="150" />
      <el-table-column prop="email" label="邮箱" width="200" />
      <el-table-column prop="full_name" label="姓名" width="120" />
      <el-table-column prop="role.name" label="角色" width="120">
        <template #default="{ row }">
          <el-tag v-if="row.role" :type="getRoleType(row.role.name)">{{ getRoleText(row.role.name) }}</el-tag>
          <span v-else>-</span>
        </template>
      </el-table-column>
      <el-table-column prop="is_superuser" label="管理员" width="100">
        <template #default="{ row }">
          <el-tag v-if="row.is_superuser" type="danger">是</el-tag>
          <span v-else>否</span>
        </template>
      </el-table-column>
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
          <el-button type="primary" link @click="handleEdit(row)">编辑</el-button>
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
      @size-change="fetchUsers"
      @current-change="fetchUsers"
    />

    <el-dialog
      v-model="dialogVisible"
      :title="dialogTitle"
      width="500px"
      :close-on-click-modal="false"
    >
      <el-form :model="formData" :rules="formRules" ref="formRef" label-width="80px">
        <el-form-item label="用户名" prop="username">
          <el-input v-model="formData.username" :disabled="isEdit" placeholder="请输入用户名" />
        </el-form-item>
        <el-form-item label="邮箱" prop="email">
          <el-input v-model="formData.email" placeholder="请输入邮箱" />
        </el-form-item>
        <el-form-item label="姓名" prop="full_name">
          <el-input v-model="formData.full_name" placeholder="请输入姓名" />
        </el-form-item>
        <el-form-item label="角色" prop="role_id">
          <el-select v-model="formData.role_id" placeholder="请选择角色" style="width: 100%">
            <el-option
              v-for="role in roles"
              :key="role.id"
              :label="getRoleText(role.name)"
              :value="role.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="密码" prop="password" :rules="isEdit ? [] : [{ required: true, message: '请输入密码', trigger: 'blur' }]">
          <el-input v-model="formData.password" type="password" :placeholder="isEdit ? '留空不修改密码' : '请输入密码'" />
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
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Plus } from '@element-plus/icons-vue'
import { getUsers, createUser, updateUser, deleteUser, getRoles } from '@/api/user'

const loading = ref(false)
const submitting = ref(false)
const dialogVisible = ref(false)
const isEdit = ref(false)
const users = ref([])
const roles = ref([])
const searchKeyword = ref('')
const formRef = ref(null)

const pagination = reactive({
  page: 1,
  limit: 10,
  total: 0
})

const formData = reactive({
  username: '',
  email: '',
  full_name: '',
  role_id: null,
  password: '',
  is_active: 1
})

const formRules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }]
}

const dialogTitle = computed(() => isEdit.value ? '编辑用户' : '新增用户')

const fetchUsers = async () => {
  loading.value = true
  try {
    const params = {
      skip: (pagination.page - 1) * pagination.limit,
      limit: pagination.limit
    }
    if (searchKeyword.value) {
      params.keyword = searchKeyword.value
    }
    const data = await getUsers(params)
    users.value = data
    pagination.total = data.length
  } catch (error) {
    console.error('获取用户列表失败:', error)
  } finally {
    loading.value = false
  }
}

const fetchRoles = async () => {
  try {
    const data = await getRoles()
    roles.value = data
  } catch (error) {
    console.error('获取角色列表失败:', error)
  }
}

const getRoleType = (name) => {
  const typeMap = {
    superadmin: 'danger',
    developer: 'primary',
    tester: 'success',
    product: 'warning',
    project_manager: 'info'
  }
  return typeMap[name] || 'info'
}

const getRoleText = (name) => {
  const textMap = {
    superadmin: '超级管理员',
    developer: '开发',
    tester: '测试',
    product: '产品',
    project_manager: '项目经理'
  }
  return textMap[name] || name
}

const formatDate = (date) => {
  if (!date) return ''
  const d = new Date(date)
  return d.toLocaleString('zh-CN')
}

const handleSearch = () => {
  pagination.page = 1
  fetchUsers()
}

const resetForm = () => {
  formData.username = ''
  formData.email = ''
  formData.full_name = ''
  formData.role_id = null
  formData.password = ''
  formData.is_active = 1
}

const handleAdd = () => {
  isEdit.value = false
  resetForm()
  dialogVisible.value = true
}

const handleEdit = (row) => {
  isEdit.value = true
  formData.username = row.username
  formData.email = row.email || ''
  formData.full_name = row.full_name || ''
  formData.role_id = row.role_id
  formData.password = ''
  formData.is_active = row.is_active
  dialogVisible.value = true
}

const handleDelete = (row) => {
  ElMessageBox.confirm(`确定要删除用户 "${row.username}" 吗？`, '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await deleteUser(row.id)
      ElMessage.success('删除成功')
      fetchUsers()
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
    const data = { ...formData }
    if (!data.password) delete data.password

    if (isEdit.value) {
      await updateUser(formData.id, data)
      ElMessage.success('更新成功')
    } else {
      await createUser(data)
      ElMessage.success('创建成功')
    }
    
    dialogVisible.value = false
    fetchUsers()
  } catch (error) {
    ElMessage.error(isEdit.value ? '更新失败' : '创建失败')
  } finally {
    submitting.value = false
  }
}

onMounted(() => {
  fetchUsers()
  fetchRoles()
})
</script>

<style scoped>
.users-page {
  background: #fff;
  padding: 20px;
  border-radius: 4px;
}

.page-toolbar {
  margin-bottom: 16px;
  display: flex;
  align-items: center;
}
</style>
