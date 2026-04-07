<template>
  <div class="permission-management-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>权限管理</span>
          <el-button type="primary" @click="handleAdd">新增权限</el-button>
        </div>
      </template>

      <!-- 搜索框 -->
      <el-form :model="searchForm" label-width="80px" class="search-form">
        <el-row :gutter="20">
          <el-col :span="6">
            <el-form-item label="权限码">
              <el-input v-model="searchForm.code" placeholder="搜索权限码" />
            </el-form-item>
          </el-col>
          <el-col :span="6">
            <el-form-item label="权限名">
              <el-input v-model="searchForm.name" placeholder="搜索权限名称" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-button @click="handleSearch">搜索</el-button>
            <el-button @click="handleReset">重置</el-button>
          </el-col>
        </el-row>
      </el-form>

      <!-- 权限列表 -->
      <el-table :data="permissionList" stripe style="width: 100%" :loading="loading">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="code" label="权限码" />
        <el-table-column prop="name" label="权限名称" />
        <el-table-column prop="description" label="描述" />
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" @click="handleEdit(row)">编辑</el-button>
            <el-button link type="danger" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination" v-if="total > 0">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[10, 20, 50]"
          :total="total"
          layout="total, sizes, prev, pager, next, jumper"
          @change="fetchPermissions"
        />
      </div>
    </el-card>

    <!-- 编辑/新增弹窗 -->
    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="500px">
      <el-form ref="formRef" :model="formData" :rules="formRules" label-width="100px">
        <el-form-item label="权限码" prop="code">
          <el-input v-model="formData.code" :disabled="isEdit" placeholder="如: user.view" />
        </el-form-item>
        <el-form-item label="权限名" prop="name">
          <el-input v-model="formData.name" placeholder="如: 查看用户" />
        </el-form-item>
        <el-form-item label="描述" prop="description">
          <el-input v-model="formData.description" type="textarea" rows="4" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSave">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getPermissionList, createPermission, updatePermission, deletePermission } from '@/apis/modules/rbac'

const loading = ref(false)
const permissionList = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)

const searchForm = reactive({
  code: '',
  name: ''
})

const dialogVisible = ref(false)
const isEdit = ref(false)
const editingId = ref(null)
const formRef = ref(null)
const formData = reactive({
  code: '',
  name: '',
  description: ''
})

const formRules = {
  code: [
    { required: true, message: '权限码不能为空', trigger: 'blur' },
    { pattern: /^[a-z0-9_.]+$/, message: '权限码只能包含小写字母、数字、点和下划线', trigger: 'blur' }
  ],
  name: [
    { required: true, message: '权限名不能为空', trigger: 'blur' }
  ]
}

const dialogTitle = computed(() => isEdit.value ? '编辑权限' : '新增权限')

const extractList = (payload) => {
  if (Array.isArray(payload)) return payload
  if (Array.isArray(payload?.results)) return payload.results
  if (Array.isArray(payload?.data)) return payload.data
  if (Array.isArray(payload?.data?.results)) return payload.data.results
  return []
}

const extractTotal = (payload, fallbackLength = 0) => {
  if (typeof payload?.count === 'number') return payload.count
  if (typeof payload?.data?.count === 'number') return payload.data.count
  return fallbackLength
}

const fetchPermissions = async () => {
  loading.value = true
  try {
    const params = {
      page: currentPage.value,
      page_size: pageSize.value
    }
    // 支持模糊搜索 - 同时搜索 code 和 name 字段
    const searchQuery = (searchForm.code || '') + ' ' + (searchForm.name || '')
    if (searchQuery.trim()) {
      params.search = searchQuery.trim()
    }
    const { data } = await getPermissionList(params)
    const rows = extractList(data)
    permissionList.value = rows
    total.value = extractTotal(data, rows.length)
  } catch (error) {
    ElMessage.error('获取权限列表失败')
  } finally {
    loading.value = false
  }
}

const handleAdd = () => {
  isEdit.value = false
  editingId.value = null
  formData.code = ''
  formData.name = ''
  formData.description = ''
  dialogVisible.value = true
}

const handleEdit = (row) => {
  isEdit.value = true
  editingId.value = row.id
  formData.code = row.code
  formData.name = row.name
  formData.description = row.description || ''
  dialogVisible.value = true
}

const handleDelete = (row) => {
  ElMessageBox.confirm(`确定删除权限"${row.name}"吗？`, '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await deletePermission(row.id)
      ElMessage.success('删除成功')
      fetchPermissions()
    } catch (error) {
      ElMessage.error(error?.response?.data?.message || '删除失败')
    }
  }).catch(() => {})
}

const handleSearch = () => {
  currentPage.value = 1
  fetchPermissions()
}

const handleReset = () => {
  searchForm.code = ''
  searchForm.name = ''
  currentPage.value = 1
  fetchPermissions()
}

const handleSave = async () => {
  if (!formRef.value) return
  try {
    const isValid = await formRef.value.validate()
    if (!isValid) return

    if (isEdit.value) {
      await updatePermission(editingId.value, formData)
      ElMessage.success('更新成功')
    } else {
      await createPermission(formData)
      ElMessage.success('创建成功')
    }
    dialogVisible.value = false
    fetchPermissions()
  } catch (error) {
    ElMessage.error(error?.response?.data?.message || '保存失败')
  }
}

onMounted(() => {
  fetchPermissions()
})
</script>

<style scoped>
.permission-management-page {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.search-form {
  margin-bottom: 20px;
}

.pagination {
  margin-top: 20px;
  text-align: right;
}
</style>
