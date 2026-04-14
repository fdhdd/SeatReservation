<template>
  <div class="seat-management-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>座位管理</span>
          <div class="header-actions">
            <el-button @click="openImportDialog">CSV 导入</el-button>
            <el-button type="primary" @click="handleAdd">新增座位</el-button>
          </div>
        </div>
      </template>

      <el-form :model="searchForm" label-width="80px" class="search-form">
        <el-row :gutter="20">
          <el-col :span="6">
            <el-form-item label="关键词">
              <el-input v-model="searchForm.search" placeholder="座位编号/自习室编码" @keyup.enter="handleSearch" />
            </el-form-item>
          </el-col>
          <el-col :span="6">
            <el-form-item label="自习室">
              <el-select v-model="searchForm.room" clearable placeholder="全部">
                <el-option v-for="room in roomOptions" :key="room.id" :label="`${room.code} - ${room.name}`" :value="room.id" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="4">
            <el-form-item label="状态">
              <el-select v-model="searchForm.is_active" clearable placeholder="全部">
                <el-option label="启用" :value="true" />
                <el-option label="停用" :value="false" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-button @click="handleSearch">搜索</el-button>
            <el-button @click="handleReset">重置</el-button>
          </el-col>
        </el-row>
      </el-form>

      <el-table :data="seatList" stripe :loading="loading">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="seat_no" label="座位编号" min-width="160" />
        <el-table-column prop="room_code" label="自习室编码" width="120" />
        <el-table-column prop="room_name" label="自习室名称" min-width="160" />
        <el-table-column label="电源" width="80">
          <template #default="{ row }">
            <el-tag :type="row.has_power ? 'success' : 'info'">{{ row.has_power ? '有' : '无' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="靠窗" width="80">
          <template #default="{ row }">
            <el-tag :type="row.is_window ? 'warning' : 'info'">{{ row.is_window ? '是' : '否' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="90">
          <template #default="{ row }">
            <el-tag :type="row.is_active ? 'success' : 'danger'">{{ row.is_active ? '启用' : '停用' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="remark" label="备注" min-width="160" />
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
          @change="fetchSeats"
        />
      </div>
    </el-card>

    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="560px">
      <el-form ref="formRef" :model="formData" :rules="formRules" label-width="100px">
        <el-form-item label="自习室" prop="room">
          <el-select v-model="formData.room" placeholder="请选择自习室" style="width: 100%">
            <el-option v-for="room in roomOptions" :key="room.id" :label="`${room.code} - ${room.name}`" :value="room.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="座位编号" prop="seat_no">
          <el-input v-model="formData.seat_no" />
        </el-form-item>
        <el-form-item label="有无电源">
          <el-switch v-model="formData.has_power" />
        </el-form-item>
        <el-form-item label="是否靠窗">
          <el-switch v-model="formData.is_window" />
        </el-form-item>
        <el-form-item label="启用状态">
          <el-switch v-model="formData.is_active" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="formData.remark" type="textarea" rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSave">保存</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="importDialogVisible" title="导入座位 CSV" width="560px">
      <el-alert
        type="info"
        :closable="false"
        title="模板表头示例: room_code,seat_no,has_power,is_window,is_active,remark"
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
import {
  createSeat,
  deleteSeat,
  getSeatList,
  importSeatCsv,
  updateSeat,
  getRoomList
} from '@/apis/modules/resources'

const loading = ref(false)
const seatList = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)
const roomOptions = ref([])

const searchForm = reactive({
  search: '',
  room: undefined,
  is_active: undefined
})

const dialogVisible = ref(false)
const isEdit = ref(false)
const editingId = ref(null)
const formRef = ref(null)
const formData = reactive({
  room: undefined,
  seat_no: '',
  has_power: false,
  is_window: false,
  is_active: true,
  remark: ''
})

const importDialogVisible = ref(false)
const selectedFile = ref(null)
const importing = ref(false)

const formRules = {
  room: [{ required: true, message: '请选择自习室', trigger: 'change' }],
  seat_no: [{ required: true, message: '座位编号不能为空', trigger: 'blur' }]
}

const dialogTitle = computed(() => (isEdit.value ? '编辑座位' : '新增座位'))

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
  try {
    const { data } = await getRoomList({ page_size: 500 })
    roomOptions.value = extractList(data)
  } catch (error) {
    ElMessage.error('获取自习室列表失败')
  }
}

const fetchSeats = async () => {
  loading.value = true
  try {
    const params = {
      page: currentPage.value,
      page_size: pageSize.value
    }
    if (searchForm.search) params.search = searchForm.search
    if (searchForm.room) params.room = searchForm.room
    if (typeof searchForm.is_active === 'boolean') params.is_active = searchForm.is_active

    const { data } = await getSeatList(params)
    const rows = extractList(data)
    seatList.value = rows
    total.value = extractTotal(data, rows.length)
  } catch (error) {
    ElMessage.error('获取座位列表失败')
  } finally {
    loading.value = false
  }
}

const resetForm = () => {
  formData.room = undefined
  formData.seat_no = ''
  formData.has_power = false
  formData.is_window = false
  formData.is_active = true
  formData.remark = ''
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
  formData.room = row.room
  formData.seat_no = row.seat_no
  formData.has_power = !!row.has_power
  formData.is_window = !!row.is_window
  formData.is_active = !!row.is_active
  formData.remark = row.remark || ''
  dialogVisible.value = true
}

const handleDelete = (row) => {
  ElMessageBox.confirm(`确定删除座位“${row.seat_no}”吗？`, '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await deleteSeat(row.id)
      ElMessage.success('删除成功')
      await fetchSeats()
    } catch (error) {
      ElMessage.error(error?.response?.data?.message || '删除失败')
    }
  }).catch(() => {})
}

const handleSearch = () => {
  currentPage.value = 1
  fetchSeats()
}

const handleReset = () => {
  searchForm.search = ''
  searchForm.room = undefined
  searchForm.is_active = undefined
  currentPage.value = 1
  fetchSeats()
}

const handleSave = async () => {
  if (!formRef.value) return
  try {
    const valid = await formRef.value.validate()
    if (!valid) return

    const payload = { ...formData }
    if (isEdit.value) {
      await updateSeat(editingId.value, payload)
      ElMessage.success('更新成功')
    } else {
      await createSeat(payload)
      ElMessage.success('创建成功')
    }

    dialogVisible.value = false
    await fetchSeats()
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
    const { data } = await importSeatCsv(formDataObj)
    const result = data?.data || {}
    ElMessage.success(`导入完成：新增 ${result.created || 0}，更新 ${result.updated || 0}，失败 ${result.failed || 0}`)
    importDialogVisible.value = false
    await fetchSeats()
  } catch (error) {
    ElMessage.error(error?.response?.data?.message || '导入失败')
  } finally {
    importing.value = false
  }
}

onMounted(async () => {
  await fetchRooms()
  await fetchSeats()
})
</script>

<style scoped>
.seat-management-page {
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