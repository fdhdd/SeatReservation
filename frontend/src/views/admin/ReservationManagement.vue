<template>
  <AppShell>
    <div class="reservation-management-page">
      <el-row :gutter="16">
        <el-col :xs="24" :sm="12" :lg="6">
          <el-card class="summary-card">
            <div class="summary-label">预约总数</div>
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

      <el-card class="turnover-card">
        <template #header>
          <div class="card-header">
            <div class="card-header__meta">
              <span class="card-title">座位周转看板</span>
              <span class="card-subtitle">基于当前筛选范围统计活跃座位、已使用座位和空闲座位占比。</span>
            </div>
            <el-button :loading="loading" @click="fetchAll">刷新</el-button>
          </div>
        </template>

        <div class="turnover-panel">
          <div class="turnover-chart" :style="turnoverChartStyle">
            <div class="turnover-chart__inner">
              <div class="turnover-rate">{{ formatPercent(stats.turnover.occupancy_rate) }}</div>
              <div class="turnover-caption">当前上座率</div>
            </div>
          </div>

          <div class="turnover-metrics">
            <div class="metric-card">
              <div class="metric-label">活跃座位</div>
              <div class="metric-value">{{ stats.turnover.total_active_seats }}</div>
            </div>
            <div class="metric-card">
              <div class="metric-label">已使用座位</div>
              <div class="metric-value">{{ stats.turnover.occupied_seats }}</div>
            </div>
            <div class="metric-card">
              <div class="metric-label">空闲座位</div>
              <div class="metric-value">{{ stats.turnover.idle_seats }}</div>
            </div>
            <div class="metric-card">
              <div class="metric-label">空闲占比</div>
              <div class="metric-value">{{ formatPercent(stats.turnover.idle_rate) }}</div>
            </div>
          </div>
        </div>

        <div class="turnover-legend">
          <span class="legend-item">
            <span class="legend-dot occupied"></span>
            已使用 {{ stats.turnover.occupied_seats }} 个
          </span>
          <span class="legend-item">
            <span class="legend-dot idle"></span>
            空闲 {{ stats.turnover.idle_seats }} 个
          </span>
        </div>
      </el-card>

      <el-card>
        <template #header>
          <div class="card-header">
            <div class="card-header__meta">
              <span class="card-title">违约用户管理</span>
              <span class="card-subtitle">展示已有违约记录的用户，可直接冻结或解冻账号权限。</span>
            </div>
            <el-tag type="danger">运营处置</el-tag>
          </div>
        </template>

        <el-table :data="violatingUsers" stripe :loading="loading" empty-text="暂无违约用户">
          <el-table-column prop="username" label="用户名" min-width="160" />
          <el-table-column prop="email" label="邮箱" min-width="200" />
          <el-table-column prop="violation_count" label="违约次数" width="120" />
          <el-table-column prop="checkin_timeout_count" label="签到超时" width="120" />
          <el-table-column label="最近违约时间" min-width="180">
            <template #default="{ row }">
              {{ formatDateTime(row.last_violation_at) }}
            </template>
          </el-table-column>
          <el-table-column label="状态" width="120">
            <template #default="{ row }">
              <el-tag :type="row.is_active ? 'success' : 'danger'">
                {{ row.is_active ? '正常' : '已冻结' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="140" fixed="right">
            <template #default="{ row }">
              <el-button
                :type="row.is_active ? 'danger' : 'success'"
                :loading="actioningUserId === row.user_id"
                plain
                size="small"
                @click="handleViolationAction(row)"
              >
                {{ row.is_active ? '冻结' : '解冻' }}
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-card>

      <el-card>
        <template #header>
          <div class="card-header">
            <div class="card-header__meta">
              <span class="card-title">预约情况总览</span>
              <span class="card-subtitle">支持按日期、状态和用户关键词筛选运营视角下的预约记录。</span>
            </div>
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
            <div class="card-header__meta">
              <span class="card-title">自习室预约热度</span>
              <span class="card-subtitle">按当前筛选条件统计预约总量、签到数和有效预约数。</span>
            </div>
            <el-tag type="info">Top 10</el-tag>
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
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'

import AppShell from '@/components/AppShell.vue'
import { getReservationList, getReservationStats } from '@/apis/modules/reservations'
import { freezeViolationUser, getViolationUsers, unfreezeViolationUser } from '@/apis/modules/violations'

const loading = ref(false)
const actioningUserId = ref(null)
const reservationList = ref([])
const violatingUsers = ref([])

const stats = reactive({
  total: 0,
  checked_in: 0,
  pending_checkin: 0,
  cancelled: 0,
  completed: 0,
  room_usage: [],
  turnover: {
    total_active_seats: 0,
    occupied_seats: 0,
    idle_seats: 0,
    occupancy_rate: 0,
    idle_rate: 0
  }
})

const searchForm = reactive({
  date_from: '',
  date_to: '',
  status: '',
  checked_in: undefined,
  user_keyword: ''
})

const turnoverChartStyle = computed(() => {
  const occupied = Math.max(0, Math.min(Number(stats.turnover.occupancy_rate || 0), 100))
  return {
    background: `conic-gradient(var(--occupied-color) 0 ${occupied}%, var(--idle-color) ${occupied}% 100%)`
  }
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

const applyStats = (payload) => {
  stats.total = payload.total || 0
  stats.checked_in = payload.checked_in || 0
  stats.pending_checkin = payload.pending_checkin || 0
  stats.cancelled = payload.cancelled || 0
  stats.completed = payload.completed || 0
  stats.room_usage = payload.room_usage || []

  const turnover = payload.turnover || {}
  stats.turnover.total_active_seats = turnover.total_active_seats || 0
  stats.turnover.occupied_seats = turnover.occupied_seats || 0
  stats.turnover.idle_seats = turnover.idle_seats || 0
  stats.turnover.occupancy_rate = Number(turnover.occupancy_rate || 0)
  stats.turnover.idle_rate = Number(turnover.idle_rate || 0)
}

const fetchReservationDashboard = async () => {
  const params = buildParams()
  const [listResponse, statsResponse] = await Promise.all([
    getReservationList(params),
    getReservationStats(params)
  ])

  reservationList.value = listResponse.data?.data || []
  applyStats(statsResponse.data?.data || {})
}

const fetchViolationUsers = async () => {
  const response = await getViolationUsers()
  violatingUsers.value = response.data?.data || []
}

const fetchAll = async () => {
  loading.value = true
  try {
    await Promise.all([fetchReservationDashboard(), fetchViolationUsers()])
  } catch (error) {
    ElMessage.error(error?.response?.data?.message || '获取运营看板数据失败')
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

const handleViolationAction = async (row) => {
  actioningUserId.value = row.user_id
  try {
    if (row.is_active) {
      await freezeViolationUser(row.user_id)
      ElMessage.success(`已冻结用户 ${row.username}`)
    } else {
      await unfreezeViolationUser(row.user_id)
      ElMessage.success(`已解冻用户 ${row.username}`)
    }
    await fetchViolationUsers()
  } catch (error) {
    ElMessage.error(error?.response?.data?.message || '更新用户状态失败')
  } finally {
    actioningUserId.value = null
  }
}

const formatPercent = (value) => `${Number(value || 0).toFixed(2)}%`

const formatDateTime = (value) => {
  if (!value) return '-'
  return String(value).replace('T', ' ').slice(0, 16)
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
  --occupied-color: #176b87;
  --idle-color: #d9ece8;
  --surface-soft: linear-gradient(135deg, #eef8f6 0%, #fbfcf7 55%, #fff6ec 100%);
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.summary-card {
  min-height: 110px;
  border-radius: 20px;
  background: var(--surface-soft);
}

.summary-label {
  color: #5f6b7a;
  font-size: 14px;
}

.summary-value {
  margin-top: 18px;
  font-size: 32px;
  font-weight: 700;
  color: #1f2d3d;
}

.summary-value.success {
  color: #2f9e44;
}

.summary-value.warning {
  color: #d97706;
}

.summary-value.danger {
  color: #dc2626;
}

.card-header,
.form-actions {
  display: flex;
  align-items: center;
}

.card-header {
  justify-content: space-between;
  gap: 12px;
}

.card-header__meta {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.card-title {
  font-size: 16px;
  font-weight: 700;
  color: #1f2d3d;
}

.card-subtitle {
  font-size: 13px;
  color: #5f6b7a;
}

.turnover-card {
  overflow: hidden;
}

.turnover-panel {
  display: grid;
  grid-template-columns: minmax(220px, 280px) 1fr;
  gap: 24px;
  align-items: center;
}

.turnover-chart {
  width: min(100%, 260px);
  aspect-ratio: 1;
  border-radius: 50%;
  padding: 18px;
  box-shadow: inset 0 0 0 1px rgba(23, 107, 135, 0.08);
}

.turnover-chart__inner {
  width: 100%;
  height: 100%;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.92);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  box-shadow: 0 18px 40px rgba(23, 107, 135, 0.08);
}

.turnover-rate {
  font-size: 34px;
  font-weight: 800;
  color: #176b87;
}

.turnover-caption {
  margin-top: 8px;
  font-size: 14px;
  color: #5f6b7a;
}

.turnover-metrics {
  display: grid;
  grid-template-columns: repeat(2, minmax(150px, 1fr));
  gap: 12px;
}

.metric-card {
  padding: 16px;
  border-radius: 18px;
  background: #f7fbfa;
  border: 1px solid #e2efec;
}

.metric-label {
  font-size: 13px;
  color: #5f6b7a;
}

.metric-value {
  margin-top: 10px;
  font-size: 28px;
  font-weight: 700;
  color: #1f2d3d;
}

.turnover-legend {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
  margin-top: 18px;
}

.legend-item {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  color: #425466;
}

.legend-dot {
  width: 10px;
  height: 10px;
  border-radius: 999px;
}

.legend-dot.occupied {
  background: var(--occupied-color);
}

.legend-dot.idle {
  background: var(--idle-color);
  border: 1px solid #b8d5cf;
}

.search-form {
  margin-top: 8px;
}

.form-actions {
  justify-content: flex-end;
  gap: 12px;
}

@media (max-width: 992px) {
  .turnover-panel {
    grid-template-columns: 1fr;
  }

  .turnover-chart {
    margin: 0 auto;
  }
}

@media (max-width: 640px) {
  .turnover-metrics {
    grid-template-columns: 1fr;
  }

  .form-actions {
    justify-content: flex-start;
  }
}
</style>
