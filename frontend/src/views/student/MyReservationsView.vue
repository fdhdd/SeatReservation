<template>
  <AppShell>
    <div class="my-reservations-page">
      <el-card>
        <template #header>
          <div class="card-header">
            <span>我的预约</span>
            <el-button :loading="loading" @click="fetchReservations">刷新</el-button>
          </div>
        </template>

        <el-form :model="filterForm" label-width="92px" class="filter-form">
          <el-row :gutter="16">
            <el-col :xs="24" :sm="12" :lg="8">
              <el-form-item label="预约日期">
                <el-date-picker
                  v-model="filterForm.reservation_date"
                  type="date"
                  value-format="YYYY-MM-DD"
                  placeholder="全部日期"
                  clearable
                  style="width: 100%"
                />
              </el-form-item>
            </el-col>
            <el-col :xs="24" :sm="12" :lg="8">
              <el-form-item label="状态">
                <el-select v-model="filterForm.status" placeholder="全部状态" clearable style="width: 100%">
                  <el-option label="已预约" value="confirmed" />
                  <el-option label="已取消" value="cancelled" />
                  <el-option label="已完成" value="completed" />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :xs="24" :sm="24" :lg="8" class="filter-actions">
              <el-button type="primary" @click="fetchReservations">查询</el-button>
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
          <el-table-column prop="room_code" label="自习室编码" width="120" />
          <el-table-column prop="room_name" label="自习室名称" min-width="150" />
          <el-table-column prop="seat_no" label="座位编号" width="130" />
          <el-table-column label="座位属性" min-width="160">
            <template #default="{ row }">
              <el-space wrap>
                <el-tag :type="row.has_power ? 'warning' : 'info'">{{ row.has_power ? '有电源' : '无电源' }}</el-tag>
                <el-tag :type="row.is_window ? 'success' : 'info'">{{ row.is_window ? '靠窗' : '普通位' }}</el-tag>
              </el-space>
            </template>
          </el-table-column>
          <el-table-column label="状态" width="110">
            <template #default="{ row }">
              <el-tag :type="statusTagType(row.status)">{{ statusText(row.status) }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column label="签到" width="150">
            <template #default="{ row }">
              <span v-if="row.checked_in_at">已签到</span>
              <span v-else-if="row.status !== 'confirmed'" class="disabled-text">不可签到</span>
              <el-button
                v-else
                link
                type="primary"
                :loading="checkingInId === row.id"
                :disabled="!row.can_check_in"
                @click="handleCheckIn(row)"
              >
                签到
              </el-button>
            </template>
          </el-table-column>
          <el-table-column label="说明" min-width="180">
            <template #default="{ row }">
              <span v-if="row.cancel_reason_display">{{ row.cancel_reason_display }}</span>
              <span v-else-if="row.checked_in_at">签到时间：{{ formatDateTime(row.checked_in_at) }}</span>
              <span v-else class="disabled-text">-</span>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="120" fixed="right">
            <template #default="{ row }">
              <el-button
                v-if="row.status === 'confirmed'"
                link
                type="danger"
                :loading="cancellingId === row.id"
                @click="handleCancel(row)"
              >
                取消预约
              </el-button>
              <span v-else class="disabled-text">无</span>
            </template>
          </el-table-column>
        </el-table>
      </el-card>
    </div>
  </AppShell>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'

import AppShell from '@/components/AppShell.vue'
import { cancelReservation, checkInReservation, getMyReservations } from '@/apis/modules/reservations'

const loading = ref(false)
const cancellingId = ref(null)
const checkingInId = ref(null)
const reservationList = ref([])

const filterForm = reactive({
  reservation_date: '',
  status: ''
})

const fetchReservations = async () => {
  loading.value = true
  try {
    const params = {}
    if (filterForm.reservation_date) params.reservation_date = filterForm.reservation_date
    if (filterForm.status) params.status = filterForm.status

    const { data } = await getMyReservations(params)
    reservationList.value = data?.data || []
  } catch (error) {
    ElMessage.error(error?.response?.data?.message || '获取预约记录失败')
  } finally {
    loading.value = false
  }
}

const handleCancel = (row) => {
  ElMessageBox.confirm(
    `确认取消 ${row.reservation_date} ${row.start_time?.slice(0, 5)}-${row.end_time?.slice(0, 5)} 的预约吗？`,
    '取消预约',
    {
      confirmButtonText: '确认取消',
      cancelButtonText: '返回',
      type: 'warning'
    }
  ).then(async () => {
    cancellingId.value = row.id
    try {
      await cancelReservation(row.id)
      ElMessage.success('取消预约成功')
      await fetchReservations()
    } catch (error) {
      ElMessage.error(error?.response?.data?.message || '取消预约失败')
    } finally {
      cancellingId.value = null
    }
  }).catch(() => {})
}

const handleCheckIn = (row) => {
  checkingInId.value = row.id
  checkInReservation(row.id)
    .then(async () => {
      ElMessage.success('签到成功')
      await fetchReservations()
    })
    .catch((error) => {
      ElMessage.error(error?.response?.data?.message || '签到失败')
    })
    .finally(() => {
      checkingInId.value = null
    })
}

const handleReset = () => {
  filterForm.reservation_date = ''
  filterForm.status = ''
  fetchReservations()
}

const statusText = (status) => {
  if (status === 'confirmed') return '已预约'
  if (status === 'cancelled') return '已取消'
  if (status === 'completed') return '已完成'
  return status || '-'
}

const statusTagType = (status) => {
  if (status === 'confirmed') return 'success'
  if (status === 'cancelled') return 'info'
  if (status === 'completed') return 'warning'
  return 'info'
}

const formatDateTime = (value) => {
  if (!value) return '-'
  return value.replace('T', ' ').slice(0, 16)
}

onMounted(() => {
  fetchReservations()
})
</script>

<style scoped>
.my-reservations-page {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.filter-form {
  margin-bottom: 12px;
}

.filter-actions {
  display: flex;
  align-items: center;
  gap: 12px;
}

.disabled-text {
  color: #909399;
}
</style>
