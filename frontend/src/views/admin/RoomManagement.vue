<template>
  <div class="room-management-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>自习室管理</span>
          <div class="header-actions">
            <el-button @click="openImportDialog">CSV 导入</el-button>
            <el-button type="primary" @click="handleAdd">新增自习室</el-button>
          </div>
        </div>
      </template>

      <el-form :model="searchForm" label-width="80px" class="search-form">
        <el-row :gutter="20">
          <el-col :span="6">
            <el-form-item label="关键词">
              <el-input v-model="searchForm.search" placeholder="编码/名称/楼宇/院系" @keyup.enter="handleSearch" />
            </el-form-item>
          </el-col>
          <el-col :span="4">
            <el-form-item label="启用状态">
              <el-select v-model="searchForm.is_active" clearable placeholder="全部">
                <el-option label="启用" :value="true" />
                <el-option label="停用" :value="false" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="14">
            <el-button @click="handleSearch">搜索</el-button>
            <el-button @click="handleReset">重置</el-button>
          </el-col>
        </el-row>
      </el-form>

      <el-table :data="roomList" stripe :loading="loading">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="code" label="编码" width="130" />
        <el-table-column prop="name" label="名称" min-width="180" />
        <el-table-column prop="building" label="楼宇" width="140" />
        <el-table-column prop="department" label="院系" width="140" />
        <el-table-column prop="capacity" label="容量" width="90" />
        <el-table-column label="开放时间" width="130">
          <template #default="{ row }">
            {{ row.open_time }} - {{ row.close_time }}
          </template>
        </el-table-column>
        <el-table-column label="通宵" width="80">
          <template #default="{ row }">
            <el-tag :type="row.is_overnight ? 'warning' : 'info'">{{ row.is_overnight ? '是' : '否' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="90">
          <template #default="{ row }">
            <el-tag :type="row.is_active ? 'success' : 'danger'">{{ row.is_active ? '启用' : '停用' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" @click="handleEdit(row)">编辑</el-button>
            <el-button link type="danger" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination" v-if="total > 0">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[10, 20, 50]"
          :total="total"
          layout="total, sizes, prev, pager, next, jumper"
          @change="fetchRooms"
        />
      </div>
    </el-card>

    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="560px">
      <el-form ref="formRef" :model="formData" :rules="formRules" label-width="100px">
        <el-form-item label="编码" prop="code">
          <el-input v-model="formData.code" :disabled="isEdit" />
        </el-form-item>
        <el-form-item label="名称" prop="name">
          <el-input v-model="formData.name" />
        </el-form-item>
        <el-form-item label="楼宇">
          <el-input v-model="formData.building" />
        </el-form-item>
        <el-form-item label="院系">
          <el-input v-model="formData.department" />
        </el-form-item>
        <el-form-item label="容量">
          <el-input-number v-model="formData.capacity" :min="0" :max="2000" style="width: 100%" />
        </el-form-item>
        <el-form-item label="开放时间">
          <el-time-picker
            v-model="formData.open_time"
            value-format="HH:mm:ss"
            format="HH:mm"
            placeholder="开放时间"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="关闭时间">
          <el-time-picker
            v-model="formData.close_time"
            value-format="HH:mm:ss"
            format="HH:mm"
            placeholder="关闭时间"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="通宵开放">
          <el-switch v-model="formData.is_overnight" />
        </el-form-item>
        <el-form-item label="启用状态">
          <el-switch v-model="formData.is_active" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="formData.description" type="textarea" rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSave">保存</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="importDialogVisible" title="导入自习室 CSV" width="560px">
      <el-alert
        type="info"
        :closable="false"
        title="模板表头示例: code,name,building,department,capacity,open_time,close_time,is_overnight,is_active,description"
      />
      <el-upload
        class="upload-area"
        drag
        action="#"
        :auto-upload="false"
        :limit="1"
        :on-change="handleFileChange"
        :on-remove="handleFileRemove"
      >
        <el-icon><UploadFilled /></el-icon>
        <div class="el-upload__text">将 CSV 文件拖到此处，或点击上传</div>
      </el-upload>
      <template #footer>
        <el-button @click="importDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="importing" @click="handleImport">开始导入</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { UploadFilled } from '@element-plus/icons-vue'
import { createRoom, deleteRoom, getRoomList, importRoomCsv, updateRoom } from '@/apis/modules/resources'

const loading = ref(false)
const roomList = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)

const searchForm = reactive({
  search: '',
  is_active: undefined
})

const dialogVisible = ref(false)
const isEdit = ref(false)
const editingId = ref(null)
const formRef = ref(null)
const formData = reactive({
  code: '',
  name: '',
  building: '',
  department: '',
  capacity: 0,
  open_time: '07:00:00',
  close_time: '22:00:00',
  is_overnight: false,
  is_active: true,
  description: ''
})

const importDialogVisible = ref(false)
const selectedFile = ref(null)
const importing = ref(false)

const formRules = {
  code: [{ required: true, message: '编码不能为空', trigger: 'blur' }],
  name: [{ required: true, message: '名称不能为空', trigger: 'blur' }]
}

const dialogTitle = computed(() => (isEdit.value ? '编辑自习室' : '新增自习室'))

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

const fetchRooms = async () => {
  loading.value = true
  try {
    const params = {
      page: currentPage.value,
      page_size: pageSize.value
    }
    if (searchForm.search) params.search = searchForm.search
    if (typeof searchForm.is_active === 'boolean') params.is_active = searchForm.is_active

    const { data } = await getRoomList(params)
    const rows = extractList(data)
    roomList.value = rows
    total.value = extractTotal(data, rows.length)
  } catch (error) {
    ElMessage.error('获取自习室列表失败')
  } finally {
    loading.value = false
  }
}

const resetForm = () => {
  formData.code = ''
  formData.name = ''
  formData.building = ''
  formData.department = ''
  formData.capacity = 0
  formData.open_time = '07:00:00'
  formData.close_time = '22:00:00'
  formData.is_overnight = false
  formData.is_active = true
  formData.description = ''
}

const handleAdd = () => {
  isEdit.value = false
  editingId.value = null
  resetForm()
  dialogVisible.value = true
}

const handleEdit = (row) => {
  isEdit.value = true
  editingId.value = row.id
  formData.code = row.code
  formData.name = row.name
  formData.building = row.building || ''
  formData.department = row.department || ''
  formData.capacity = row.capacity || 0
  formData.open_time = row.open_time || '07:00:00'
  formData.close_time = row.close_time || '22:00:00'
  formData.is_overnight = !!row.is_overnight
  formData.is_active = !!row.is_active
  formData.description = row.description || ''
  dialogVisible.value = true
}

const handleDelete = (row) => {
  ElMessageBox.confirm(`确定删除自习室“${row.name}”吗？`, '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await deleteRoom(row.id)
      ElMessage.success('删除成功')
      await fetchRooms()
    } catch (error) {
      ElMessage.error(error?.response?.data?.message || '删除失败')
    }
  }).catch(() => {})
}

const handleSearch = () => {
  currentPage.value = 1
  fetchRooms()
}

const handleReset = () => {
  searchForm.search = ''
  searchForm.is_active = undefined
  currentPage.value = 1
  fetchRooms()
}

const handleSave = async () => {
  if (!formRef.value) return
  try {
    const valid = await formRef.value.validate()
    if (!valid) return

    const payload = { ...formData }
    if (isEdit.value) {
      await updateRoom(editingId.value, payload)
      ElMessage.success('更新成功')
    } else {
      await createRoom(payload)
      ElMessage.success('创建成功')
    }
    dialogVisible.value = false
    await fetchRooms()
  } catch (error) {
    ElMessage.error(error?.response?.data?.message || '保存失败')
  }
}

const openImportDialog = () => {
  selectedFile.value = null
  importDialogVisible.value = true
}

const handleFileChange = (file) => {
  selectedFile.value = file.raw
}

const handleFileRemove = () => {
  selectedFile.value = null
}

const handleImport = async () => {
  if (!selectedFile.value) {
    ElMessage.warning('请先选择 CSV 文件')
    return
  }

  importing.value = true
  try {
    const formDataObj = new FormData()
    formDataObj.append('file', selectedFile.value)
    const { data } = await importRoomCsv(formDataObj)
    const result = data?.data || {}
    ElMessage.success(`导入完成：新增 ${result.created || 0}，更新 ${result.updated || 0}，失败 ${result.failed || 0}`)
    importDialogVisible.value = false
    await fetchRooms()
  } catch (error) {
    ElMessage.error(error?.response?.data?.message || '导入失败')
  } finally {
    importing.value = false
  }
}

onMounted(() => {
  fetchRooms()
})
</script>

<style scoped>
.room-management-page {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-actions {
  display: flex;
  gap: 8px;
}

.search-form {
  margin-bottom: 20px;
}

.pagination {
  margin-top: 20px;
  text-align: right;
}

.upload-area {
  margin-top: 16px;
}
</style>