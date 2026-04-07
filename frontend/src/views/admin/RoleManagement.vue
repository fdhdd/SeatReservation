<template>
  <div class="role-management-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>角色管理</span>
          <el-button type="primary" @click="handleAdd">新增角色</el-button>
        </div>
      </template>

      <!-- 搜索框 -->
      <el-form :model="searchForm" label-width="80px" class="search-form">
        <el-row :gutter="20">
          <el-col :span="6">
            <el-form-item label="角色标识">
              <el-input v-model="searchForm.code" placeholder="搜索角色标识" />
            </el-form-item>
          </el-col>
          <el-col :span="6">
            <el-form-item label="角色名称">
              <el-input v-model="searchForm.name" placeholder="搜索角色名称" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-button @click="handleSearch">搜索</el-button>
            <el-button @click="handleReset">重置</el-button>
          </el-col>
        </el-row>
      </el-form>

      <!-- 角色列表 -->
      <el-table :data="roleList" stripe style="width: 100%" :loading="loading">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="code" label="角色标识" />
        <el-table-column prop="name" label="角色名称" />
        <el-table-column prop="description" label="描述" />
        <el-table-column label="权限数" width="100">
          <template #default="{ row }">
            {{ row.permissions?.length || 0 }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="280" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" @click="handleEdit(row)">编辑</el-button>
            <el-button link type="primary" @click="handleBindPermissions(row)">权限配置</el-button>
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
          @change="fetchRoles"
        />
      </div>
    </el-card>

    <!-- 编辑/新增弹窗 -->
    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="500px">
      <el-form ref="formRef" :model="formData" :rules="formRules" label-width="100px">
        <el-form-item label="角色标识" prop="code">
          <el-input v-model="formData.code" :disabled="isEdit" />
        </el-form-item>
        <el-form-item label="角色名称" prop="name">
          <el-input v-model="formData.name" />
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

    <!-- 权限配置弹窗 -->
    <el-dialog v-model="permissionDialogVisible" title="配置角色权限" width="600px">
      <div v-if="selectedRole">
        <p class="role-name">角色: {{ selectedRole.name }}</p>
        <el-tree
          :key="selectedRole?.id"
          ref="permissionTreeRef"
          :data="permissionTreeData"
          show-checkbox
          node-key="id"
          :props="{ children: 'children', label: 'label' }"
          default-expand-all
          :default-checked-keys="selectedPermissionIds"
        />
      </div>
      <template #footer>
        <el-button @click="permissionDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSavePermissions">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getRoleList, createRole, updateRole, deleteRole, bindRolePermissions, getPermissionList } from '@/apis/modules/rbac'

const loading = ref(false)
const roleList = ref([])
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
    { required: true, message: '角色标识不能为空', trigger: 'blur' },
    { min: 2, max: 50, message: '角色标识长度为2-50个字符', trigger: 'blur' }
  ],
  name: [
    { required: true, message: '角色名称不能为空', trigger: 'blur' },
    { min: 2, max: 50, message: '角色名称长度为2-50个字符', trigger: 'blur' }
  ]
}

const dialogTitle = computed(() => isEdit.value ? '编辑角色' : '新增角色')

// 权限配置相关
const permissionDialogVisible = ref(false)
const selectedRole = ref(null)
const selectedPermissionIds = ref([])
const permissionTreeRef = ref(null)
const permissionTreeData = ref([])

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

const buildPermissionTree = (permissions) => {
  const groups = new Map()
  permissions.forEach((perm) => {
    const prefix = perm.code?.split('.')?.[0] || 'other'
    const groupKey = `group_${prefix}`
    if (!groups.has(groupKey)) {
      groups.set(groupKey, {
        id: groupKey,
        label: prefix.toUpperCase(),
        children: []
      })
    }
    groups.get(groupKey).children.push({
      id: perm.id,
      label: `${perm.name} (${perm.code})`
    })
  })
  return Array.from(groups.values())
}

const fetchPermissions = async () => {
  try {
    const { data } = await getPermissionList()
    const permissions = extractList(data)
    permissionTreeData.value = buildPermissionTree(permissions)
  } catch (error) {
    ElMessage.error('获取权限列表失败')
  }
}

const fetchRoles = async () => {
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
    const { data } = await getRoleList(params)
    const rows = extractList(data)
    roleList.value = rows
    total.value = extractTotal(data, rows.length)
  } catch (error) {
    ElMessage.error('获取角色列表失败')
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
  ElMessageBox.confirm(`确定删除角色"${row.name}"吗？`, '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await deleteRole(row.id)
      ElMessage.success('删除成功')
      fetchRoles()
    } catch (error) {
      ElMessage.error(error?.response?.data?.message || '删除失败')
    }
  }).catch(() => {})
}

const handleSearch = () => {
  currentPage.value = 1
  fetchRoles()
}

const handleReset = () => {
  searchForm.code = ''
  searchForm.name = ''
  currentPage.value = 1
  fetchRoles()
}

const handleSave = async () => {
  if (!formRef.value) return
  try {
    const isValid = await formRef.value.validate()
    if (!isValid) return

    if (isEdit.value) {
      await updateRole(editingId.value, formData)
      ElMessage.success('更新成功')
    } else {
      await createRole(formData)
      ElMessage.success('创建成功')
    }
    dialogVisible.value = false
    fetchRoles()
  } catch (error) {
    ElMessage.error(error?.response?.data?.message || '保存失败')
  }
}

const handleBindPermissions = (row) => {
  selectedRole.value = row
  selectedPermissionIds.value = row.permissions?.map(p => p.id) || []
  permissionDialogVisible.value = true
}

const handleSavePermissions = async () => {
  if (!permissionTreeRef.value || !selectedRole.value) return

  try {
    const checkedKeys = permissionTreeRef.value.getCheckedKeys()
    const halfCheckedKeys = permissionTreeRef.value.getHalfCheckedKeys()
    const permission_ids = [...checkedKeys, ...halfCheckedKeys].filter(id => typeof id === 'number')
    
    await bindRolePermissions(selectedRole.value.id, { permission_ids })
    ElMessage.success('权限配置成功')
    permissionDialogVisible.value = false
    fetchRoles()
  } catch (error) {
    ElMessage.error(error?.response?.data?.message || '权限配置失败')
  }
}

onMounted(() => {
  fetchPermissions()
  fetchRoles()
})
</script>

<style scoped>
.role-management-page {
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

.role-name {
  margin-bottom: 16px;
  font-weight: bold;
  color: #303133;
}
</style>
