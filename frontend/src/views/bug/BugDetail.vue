<template>
  <div class="bug-detail-page">
    <div class="page-header">
      <el-button link @click="goBack">
        <el-icon><ArrowLeft /></el-icon>
        返回列表
      </el-button>
      <h2 class="bug-title">{{ bug?.title }}</h2>
      <div class="bug-actions">
        <el-button type="primary" @click="handleEdit">编辑</el-button>
        <el-dropdown @command="handleAction">
          <el-button type="primary">
            操作
            <el-icon><ArrowDown /></el-icon>
          </el-button>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="assign">指派</el-dropdown-item>
              <el-dropdown-item command="fix" v-if="['assigned', 'in_progress', 'reopened'].includes(bug?.status)">
                标记修复
              </el-dropdown-item>
              <el-dropdown-item command="close" v-if="['fixed', 'verified'].includes(bug?.status)">
                关闭
              </el-dropdown-item>
              <el-dropdown-item command="reopen" v-if="bug?.status === 'closed'">
                重新打开
              </el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </div>
    </div>

    <el-row :gutter="20">
      <el-col :span="16">
        <el-card class="detail-card">
          <template #header>
            <span>基本信息</span>
          </template>
          <el-descriptions :column="2" border>
            <el-descriptions-item label="ID">{{ bug?.id }}</el-descriptions-item>
            <el-descriptions-item label="项目">
              {{ bug?.project?.name || '-' }}
            </el-descriptions-item>
            <el-descriptions-item label="状态">
              <el-tag :type="getStatusType(bug?.status)">{{ getStatusText(bug?.status) }}</el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="严重程度">
              <el-tag :type="getSeverityType(bug?.severity)">{{ getSeverityText(bug?.severity) }}</el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="优先级">
              <el-tag :type="getPriorityType(bug?.priority)">{{ getPriorityText(bug?.priority) }}</el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="环境">{{ bug?.environment || '-' }}</el-descriptions-item>
            <el-descriptions-item label="创建人">
              {{ bug?.creator?.full_name || bug?.creator?.username || '-' }}
            </el-descriptions-item>
            <el-descriptions-item label="指派人">
              {{ bug?.assignee?.full_name || bug?.assignee?.username || '-' }}
            </el-descriptions-item>
            <el-descriptions-item label="创建时间">{{ formatDate(bug?.created_at) }}</el-descriptions-item>
            <el-descriptions-item label="更新时间">{{ formatDate(bug?.updated_at) }}</el-descriptions-item>
          </el-descriptions>

          <div class="detail-section" v-if="bug?.description">
            <h4>描述</h4>
            <p class="detail-text">{{ bug?.description }}</p>
          </div>

          <div class="detail-section" v-if="bug?.steps_to_reproduce">
            <h4>复现步骤</h4>
            <p class="detail-text">{{ bug?.steps_to_reproduce }}</p>
          </div>

          <div class="detail-section" v-if="bug?.expected_result || bug?.actual_result">
            <el-row :gutter="20">
              <el-col :span="12" v-if="bug?.expected_result">
                <h4>预期结果</h4>
                <p class="detail-text">{{ bug?.expected_result }}</p>
              </el-col>
              <el-col :span="12" v-if="bug?.actual_result">
                <h4>实际结果</h4>
                <p class="detail-text">{{ bug?.actual_result }}</p>
              </el-col>
            </el-row>
          </div>
        </el-card>

        <el-card class="detail-card">
          <template #header>
            <span>历史记录</span>
          </template>
          <el-timeline v-if="bug?.history?.length > 0">
            <el-timeline-item
              v-for="item in bug?.history"
              :key="item.id"
              :timestamp="formatDate(item.created_at)"
              placement="top"
            >
              <div class="timeline-content">
                <span class="action-text">{{ getActionText(item) }}</span>
              </div>
            </el-timeline-item>
          </el-timeline>
          <el-empty v-else description="暂无历史记录" />
        </el-card>
      </el-col>

      <el-col :span="8">
        <el-card class="detail-card">
          <template #header>
            <span>添加评论</span>
          </template>
          <el-input
            v-model="commentContent"
            type="textarea"
            :rows="3"
            placeholder="输入评论内容..."
          />
          <div style="margin-top: 12px; text-align: right;">
            <el-button type="primary" @click="handleAddComment" :loading="commenting">
              提交
            </el-button>
          </div>
        </el-card>

        <el-card class="detail-card">
          <template #header>
            <span>评论列表</span>
          </template>
          <div v-if="bug?.comments?.length > 0" class="comments-list">
            <div v-for="comment in bug?.comments" :key="comment.id" class="comment-item">
              <div class="comment-header">
                <el-avatar :size="32">U</el-avatar>
                <span class="comment-user">{{ comment.user_id }}</span>
                <span class="comment-time">{{ formatDate(comment.created_at) }}</span>
              </div>
              <div class="comment-content">{{ comment.content }}</div>
            </div>
          </div>
          <el-empty v-else description="暂无评论" />
        </el-card>
      </el-col>
    </el-row>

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
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { ArrowLeft, ArrowDown } from '@element-plus/icons-vue'
import { getBug, updateBug, assignBug, fixBug, closeBug, reopenBug, addBugComment } from '@/api/bug'
import { getUsers } from '@/api/user'

const route = useRoute()
const router = useRouter()

const bug = ref(null)
const users = ref([])
const commentContent = ref('')
const assignToUser = ref(null)
const assignDialogVisible = ref(false)
const commenting = ref(false)
const assigning = ref(false)

const fetchBug = async () => {
  const bugId = route.params.id
  if (!bugId) return
  
  try {
    const data = await getBug(bugId)
    bug.value = data
  } catch (error) {
    ElMessage.error('获取Bug详情失败')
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

const goBack = () => {
  router.push('/bugs')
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

const getActionText = (item) => {
  const actionMap = {
    create: '创建了Bug',
    update: `修改了${item.field_name}`,
    assign: '指派了Bug',
    fix: '标记为已修复',
    close: '关闭了Bug',
    reopen: '重新打开了Bug',
    comment: '添加了评论'
  }
  
  let text = actionMap[item.action] || item.action
  
  if (item.field_name && item.action === 'update') {
    if (item.old_value && item.new_value) {
      text += `: ${item.old_value} → ${item.new_value}`
    }
  } else if (item.action === 'assign') {
    if (item.new_value) {
      text += `给用户 ${item.new_value}`
    }
  }
  
  return text
}

const handleEdit = () => {
  ElMessage.info('请返回列表页进行编辑')
}

const handleAction = (action) => {
  if (action === 'assign') {
    assignToUser.value = bug.value.assigned_to
    assignDialogVisible.value = true
  } else if (action === 'fix') {
    ElMessageBox.confirm('确定要标记此Bug为已修复吗？', '提示', {
      type: 'warning'
    }).then(async () => {
      try {
        await fixBug(bug.value.id)
        ElMessage.success('操作成功')
        fetchBug()
      } catch (error) {
        ElMessage.error('操作失败')
      }
    }).catch(() => {})
  } else if (action === 'close') {
    ElMessageBox.confirm('确定要关闭此Bug吗？', '提示', {
      type: 'warning'
    }).then(async () => {
      try {
        await closeBug(bug.value.id)
        ElMessage.success('操作成功')
        fetchBug()
      } catch (error) {
        ElMessage.error('操作失败')
      }
    }).catch(() => {})
  } else if (action === 'reopen') {
    ElMessageBox.confirm('确定要重新打开此Bug吗？', '提示', {
      type: 'warning'
    }).then(async () => {
      try {
        await reopenBug(bug.value.id)
        ElMessage.success('操作成功')
        fetchBug()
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
    await assignBug(bug.value.id, assignToUser.value)
    ElMessage.success('指派成功')
    assignDialogVisible.value = false
    fetchBug()
  } catch (error) {
    ElMessage.error('指派失败')
  } finally {
    assigning.value = false
  }
}

const handleAddComment = async () => {
  if (!commentContent.value.trim()) {
    ElMessage.warning('请输入评论内容')
    return
  }
  commenting.value = true
  try {
    await addBugComment(bug.value.id, { content: commentContent.value })
    ElMessage.success('评论成功')
    commentContent.value = ''
    fetchBug()
  } catch (error) {
    ElMessage.error('评论失败')
  } finally {
    commenting.value = false
  }
}

onMounted(() => {
  fetchBug()
  fetchUsers()
})
</script>

<style scoped>
.bug-detail-page {
  padding: 0;
}

.page-header {
  background: #fff;
  padding: 16px 20px;
  margin-bottom: 20px;
  border-radius: 4px;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.bug-title {
  flex: 1;
  margin: 0 20px;
  font-size: 18px;
  font-weight: 500;
}

.bug-actions {
  display: flex;
  gap: 12px;
}

.detail-card {
  margin-bottom: 20px;
}

.detail-section {
  margin-top: 20px;
}

.detail-section h4 {
  margin: 0 0 8px 0;
  font-size: 14px;
  font-weight: 500;
  color: #606266;
}

.detail-text {
  margin: 0;
  line-height: 1.6;
  color: #333;
  white-space: pre-wrap;
}

.timeline-content {
  background: #f5f7fa;
  padding: 8px 12px;
  border-radius: 4px;
}

.action-text {
  color: #333;
}

.comments-list {
  max-height: 400px;
  overflow-y: auto;
}

.comment-item {
  padding: 12px 0;
  border-bottom: 1px solid #ebeef5;
}

.comment-item:last-child {
  border-bottom: none;
}

.comment-header {
  display: flex;
  align-items: center;
  margin-bottom: 8px;
}

.comment-user {
  margin: 0 8px;
  font-weight: 500;
}

.comment-time {
  color: #909399;
  font-size: 12px;
}

.comment-content {
  color: #333;
  line-height: 1.6;
  padding-left: 44px;
}
</style>
