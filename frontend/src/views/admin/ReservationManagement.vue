<template>
  <AppShell>
    <div class="reservation-management-page">
      <el-row :gutter="16">
        <el-col :xs="24" :sm="12" :lg="6">
          <el-card class="summary-card">
            <div class="summary-label">总预约数</div>
            <div class="summary-value">{{ stats.total }}</div>
          </el-card>
        </el-col>
        <el-col :xs="24" :sm="12" :lg="6">
          <el-card class="summary-card">
            <div class="summary-label">已签到</div>
            <div class="summary-value success">{{ stats.checked_in }}</div>
          </el-card>
        </el-col>
        <el-col :xs="24" :sm="12" :lg="6">
          <el-card class="summary-card">
            <div class="summary-label">待签到</div>
            <div class="summary-value warning">{{ stats.pending_checkin }}</div>
          </el-card>
        </el-col>
        <el-col :xs="24" :sm="12" :lg="6">
          <el-card class="summary-card">
            <div class="summary-label">已取消</div>
            <div class="summary-value danger">{{ stats.cancelled }}</div>
          </el-card>
        </el-col>
      </el-row>

      <el-card>
        <template #header>
          <div class="card-header">
            <span>预约情况总览</span>
            <el-button :loading="loading" @click="fetchAll">刷新</el-button>
          </div>
        </template>

        <el-form :model="searchForm" label-width="88px" class="search-form">
          <el-row :gutter="16">
            <el-col :xs="24" :sm="12" :lg="6">
              <el-form-item label="开始日期">
                <el-date-picker
                  v-model="searchForm.date_from"
                  type="date"
                  value-format="YYYY-MM-DD"
                  placeholder="开始日期"
                  style="width: 100%"
                />
              </el-form-item>
            </el-col>
            <el-col :xs="24" :sm="12" :lg="6">
              <el-form-item label="结束日期">
                <el-date-picker
                  v-model="searchForm.date_to"
                  type="date"
                  value-format="YYYY-MM-DD"
                  placeholder="结束日期"
                  style="width: 100%"
                />
              </el-form-item>
            </el-col>
            <el-col :xs="24" :sm="12" :lg="6">
              <el-form-item label="预约状态">
                <el-select v-model="searchForm.status" clearable placeholder="全部" style="width: 100%">
                  <el-option label="已预约" value="confirmed" />
                  <el-option label="已取消" value="cancelled" />
                  <el-option label="已完成" value="completed" />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :xs="24" :sm="12" :lg="6">
              <el-form-item label="签到情况">
                <el-select v-model="searchForm.checked_in" clearable placeholder="全部" style="width: 100%">
                  <el-option label="已签到" :value="true" />
                  <el-option label="未签到" :value="false" />
                </el-select>
              </el-form-item>
            </el-col>
          </el-row>

          <el-row :gutter="16">
            <el-col :xs="24" :sm="12" :lg="8">
              <el-form-item label="学生账号">
                <el-input v-model="searchForm.user_keyword" placeholder="按用户名模糊搜索" clearable />
              </el-form-item>
            </el-col>
            <el-col :xs="24" :sm="12" :lg="16" class="form-actions">
              <el-button type="primary" @click="fetchAll">搜索</el-button>
              <el-button @click="handleReset">重置</el-button>
            </el-col>
          </el-row>
        </el-form>

        <el-table :data="reservationList" stripe :loading="loading">
          <el-table-column prop="reservation_date" label="日期" width="120" />
          <el-table-column label="时间" width="140">
            <template #default="{ row }">
              {{ row.start_time?.slice(0, 5) }} - {{ row.end_time?.slice(0, 5) }}
            </template>
          </el-table-column>
          <el-table-column prop="room_code" label="自习室编码" width="130" />
          <el-table-column prop="room_name" label="自习室名称" min-width="150" />
          <el-table-column prop="seat_no" label="座位号" width="130" />
          <el-table-column prop="user" label="学生" min-width="140">
            <template #default="{ row }">
              {{ row.username || row.user_name || row.user }}
            </template>
          </el-table-column>
          <el-table-column label="状态" width="110">
            <template #default="{ row }">
              <el-tag :type="statusTagType(row.status)">{{ statusLabel(row.status) }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column label="签到" width="120">
            <template #default="{ row }">
              <el-tag :type="row.checked_in_at ? 'success' : 'info'">
                {{ row.checked_in_at ? '已签到' : '未签到' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="cancel_reason_display" label="取消原因" min-width="140" />
        </el-table>
      </el-card>

      <el-card>
        <template #header>
          <div class="card-header">
            <span>自习室预约热度</span>
            <el-tag type="info">按当前筛选条件统计</el-tag>
          </div>
        </template>

        <el-table :data="stats.room_usage || []" stripe>
          <el-table-column prop="room_code" label="自习室编码" width="130" />
          <el-table-column prop="room_name" label="自习室名称" min-width="180" />
          <el-table-column prop="total" label="预约总数" width="120" />
          <el-table-column prop="checked_in" label="已签到数" width="120" />
          <el-table-column prop="confirmed" label="当前有效预约" width="140" />
        </el-table>
      </el-card>
    </div>
  </AppShell>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'

import AppShell from '@/components/AppShell.vue'
import { getReservationList, getReservationStats } from '@/apis/modules/reservations'

const loading = ref(false)
const reservationList = ref([])
const stats = reactive({
  total: 0,
  checked_in: 0,
  pending_checkin: 0,
  cancelled: 0,
  completed: 0,
  room_usage: []
})

const searchForm = reactive({
  date_from: '',
  date_to: '',
  status: '',
  checked_in: undefined,
  user_keyword: ''
})

const buildParams = () => {
  const params = {}
  if (searchForm.date_from) params.date_from = searchForm.date_from
  if (searchForm.date_to) params.date_to = searchForm.date_to
  if (searchForm.status) params.status = searchForm.status
  if (typeof searchForm.checked_in === 'boolean') params.checked_in = searchForm.checked_in
  if (searchForm.user_keyword.trim()) params.user_keyword = searchForm.user_keyword.trim()
  return params
}

const fetchAll = async () => {
  loading.value = true
  try {
    const params = buildParams()
    const [listResponse, statsResponse] = await Promise.all([
      getReservationList(params),
      getReservationStats(params)
    ])
    reservationList.value = listResponse.data?.data || []

    const payload = statsResponse.data?.data || {}
    stats.total = payload.total || 0
    stats.checked_in = payload.checked_in || 0
    stats.pending_checkin = payload.pending_checkin || 0
    stats.cancelled = payload.cancelled || 0
    stats.completed = payload.completed || 0
    stats.room_usage = payload.room_usage || []
  } catch (error) {
    ElMessage.error(error?.response?.data?.message || '获取预约情况失败')
  } finally {
    loading.value = false
  }
}

const handleReset = () => {
  searchForm.date_from = ''
  searchForm.date_to = ''
  searchForm.status = ''
  searchForm.checked_in = undefined
  searchForm.user_keyword = ''
  fetchAll()
}

const statusLabel = (status) => {
  if (status === 'confirmed') return '已预约'
  if (status === 'cancelled') return '已取消'
  if (status === 'completed') return '已完成'
  return status || '-'
}

const statusTagType = (status) => {
  if (status === 'confirmed') return 'warning'
  if (status === 'cancelled') return 'danger'
  if (status === 'completed') return 'success'
  return 'info'
}

onMounted(() => {
  fetchAll()
})
</script>

<style scoped>
.reservation-management-page {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.summary-card {
  min-height: 110px;
}

.summary-label {
  color: #606266;
  font-size: 14px;
}

.summary-value {
  margin-top: 18px;
  font-size: 32px;
  font-weight: 700;
  color: #303133;
}

.summary-value.success {
  color: #67c23a;
}

.summary-value.warning {
  color: #e6a23c;
}

.summary-value.danger {
  color: #f56c6c;
}

.card-header,
.form-actions {
  display: flex;
  align-items: center;
}

.card-header {
  justify-content: space-between;
}

.search-form {
  margin-top: 8px;
}

.form-actions {
  gap: 12px;
}
</style>
