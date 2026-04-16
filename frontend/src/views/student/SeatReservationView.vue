<template>
  <AppShell>
    <div class="reservation-page">
      <el-card>
        <template #header>
          <div class="card-header">
            <span>预约选座</span>
            <el-button type="primary" :loading="searching" @click="fetchAvailableSeats">筛选座位</el-button>
          </div>
        </template>

        <el-form :model="searchForm" label-width="92px" class="search-form">
          <el-row :gutter="16">
            <el-col :xs="24" :sm="12" :lg="6">
              <el-form-item label="预约日期">
                <el-date-picker
                  v-model="searchForm.reservation_date"
                  type="date"
                  value-format="YYYY-MM-DD"
                  placeholder="选择日期"
                  style="width: 100%"
                />
              </el-form-item>
            </el-col>
            <el-col :xs="24" :sm="12" :lg="6">
              <el-form-item label="开始整点">
                <el-select v-model="searchForm.start_hour" placeholder="选择整点" style="width: 100%">
                  <el-option v-for="item in hourOptions" :key="item.value" :label="item.label" :value="item.value" />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :xs="24" :sm="12" :lg="6">
              <el-form-item label="预约时长">
                <el-select v-model="searchForm.duration_hours" placeholder="选择时长" style="width: 100%">
                  <el-option
                    v-for="hours in durationOptions"
                    :key="hours"
                    :label="`${hours} 小时`"
                    :value="hours"
                  />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :xs="24" :sm="12" :lg="6">
              <el-form-item label="自习室关键词">
                <el-input v-model="searchForm.room_keyword" placeholder="如 A-101 / L-301" clearable />
              </el-form-item>
            </el-col>
          </el-row>

          <el-row :gutter="16">
            <el-col :xs="24" :sm="12" :lg="6">
              <el-form-item label="电源">
                <el-select v-model="searchForm.has_power" placeholder="全部" clearable style="width: 100%">
                  <el-option label="全部" :value="undefined" />
                  <el-option label="有电源" :value="true" />
                  <el-option label="无电源" :value="false" />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :xs="24" :sm="12" :lg="6">
              <el-form-item label="靠窗">
                <el-select v-model="searchForm.is_window" placeholder="全部" clearable style="width: 100%">
                  <el-option label="全部" :value="undefined" />
                  <el-option label="靠窗" :value="true" />
                  <el-option label="非靠窗" :value="false" />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :xs="24" :sm="12" :lg="12" class="filter-actions">
              <el-button @click="handleReset">重置</el-button>
              <el-tag type="warning">最多 {{ reservationRules.max_hours }} 小时，必须按整点预约</el-tag>
              <el-tag type="info">示例数据中有 A-101、A-102、L-301、N-001 等房间</el-tag>
            </el-col>
          </el-row>
        </el-form>
      </el-card>

      <el-alert
        class="tips-alert"
        type="info"
        :closable="false"
        :title="`当前后端未提供学生专用的自习室列表接口，所以页面默认先筛出可预约座位，再用“自习室关键词”做前端过滤。预约开始前 ${reservationRules.checkin_early_minutes} 分钟可以签到，开始后 ${reservationRules.checkin_grace_minutes} 分钟内仍可签到，超时则自动释放座位并记录违约。`"
      />

      <el-card>
        <template #header>
          <div class="card-header">
            <span>可预约座位</span>
            <el-tag type="success">{{ filteredSeats.length }} 个结果</el-tag>
          </div>
        </template>

        <el-empty v-if="!searching && filteredSeats.length === 0" description="没有符合条件的可预约座位" />

        <el-row v-else :gutter="16">
          <el-col v-for="seat in filteredSeats" :key="seat.id" :xs="24" :sm="12" :lg="8">
            <el-card shadow="hover" class="seat-card">
              <div class="seat-card__top">
                <div>
                  <div class="seat-title">{{ seat.seat_no }}</div>
                  <div class="seat-room">{{ seat.room_code }} · {{ seat.room_name }}</div>
                </div>
                <el-tag type="success">可预约</el-tag>
              </div>

              <div class="seat-meta">
                <el-tag :type="seat.has_power ? 'warning' : 'info'">{{ seat.has_power ? '有电源' : '无电源' }}</el-tag>
                <el-tag :type="seat.is_window ? 'success' : 'info'">{{ seat.is_window ? '靠窗' : '普通位' }}</el-tag>
              </div>

              <div class="seat-remark" v-if="seat.remark">
                {{ seat.remark }}
              </div>

              <el-button class="reserve-button" type="primary" :loading="reservingSeatId === seat.id" @click="handleReserve(seat)">
                预约此座位
              </el-button>
            </el-card>
          </el-col>
        </el-row>
      </el-card>

      <el-card v-if="reusableHistorySeats.length > 0">
        <template #header>
          <div class="card-header">
            <span>历史预约座位</span>
            <el-tag type="warning">{{ reusableHistorySeats.length }} 个可再次预约</el-tag>
          </div>
        </template>

        <el-row :gutter="16">
          <el-col v-for="seat in reusableHistorySeats" :key="`history-${seat.id}`" :xs="24" :sm="12" :lg="8">
            <el-card shadow="hover" class="seat-card history-card">
              <div class="seat-card__top">
                <div>
                  <div class="seat-title">{{ seat.seat_no }}</div>
                  <div class="seat-room">{{ seat.room_code }} · {{ seat.room_name }}</div>
                </div>
                <el-tag type="warning">历史常用</el-tag>
              </div>

              <div class="history-tip">上次预约日期：{{ seat.historyDate }}</div>

              <div class="seat-meta">
                <el-tag :type="seat.has_power ? 'warning' : 'info'">{{ seat.has_power ? '有电源' : '无电源' }}</el-tag>
                <el-tag :type="seat.is_window ? 'success' : 'info'">{{ seat.is_window ? '靠窗' : '普通位' }}</el-tag>
              </div>

              <el-button class="reserve-button" type="primary" :loading="reservingSeatId === seat.id" @click="handleReserve(seat)">
                再次预约此座位
              </el-button>
            </el-card>
          </el-col>
        </el-row>
      </el-card>
    </div>
  </AppShell>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'

import AppShell from '@/components/AppShell.vue'
import { createReservation, getAvailableSeats, getMyReservations, getReservationRules } from '@/apis/modules/reservations'

const tomorrow = new Date()
tomorrow.setDate(tomorrow.getDate() + 1)

const formatDate = (value) => {
  const year = value.getFullYear()
  const month = `${value.getMonth() + 1}`.padStart(2, '0')
  const day = `${value.getDate()}`.padStart(2, '0')
  return `${year}-${month}-${day}`
}

const availableSeats = ref([])
const historyReservations = ref([])
const searching = ref(false)
const reservingSeatId = ref(null)
const reservationRules = reactive({
  max_hours: 4,
  checkin_early_minutes: 15,
  checkin_grace_minutes: 15
})

const searchForm = reactive({
  reservation_date: formatDate(tomorrow),
  start_hour: '08:00:00',
  duration_hours: 2,
  has_power: undefined,
  is_window: undefined,
  room_keyword: ''
})

const hourOptions = Array.from({ length: 24 }, (_, hour) => {
  const value = `${`${hour}`.padStart(2, '0')}:00:00`
  return {
    value,
    label: `${`${hour}`.padStart(2, '0')}:00`
  }
})

const durationOptions = computed(() => Array.from({ length: reservationRules.max_hours }, (_, idx) => idx + 1))

const endTime = computed(() => {
  const [hourText] = searchForm.start_hour.split(':')
  const endHour = Number(hourText) + Number(searchForm.duration_hours)
  return `${`${endHour}`.padStart(2, '0')}:00:00`
})

const filteredSeats = computed(() => {
  const keyword = searchForm.room_keyword.trim().toLowerCase()
  if (!keyword) return availableSeats.value

  return availableSeats.value.filter(seat =>
    `${seat.room_code} ${seat.room_name}`.toLowerCase().includes(keyword)
  )
})

const reusableHistorySeats = computed(() => {
  const seenSeatIds = new Set()
  const availableSeatMap = new Map(availableSeats.value.map(item => [item.id, item]))

  return historyReservations.value
    .filter(item => item.seat && availableSeatMap.has(item.seat))
    .filter((item) => {
      if (seenSeatIds.has(item.seat)) {
        return false
      }
      seenSeatIds.add(item.seat)
      return true
    })
    .map(item => ({
      ...availableSeatMap.get(item.seat),
      historyDate: item.reservation_date,
      historyStatus: item.status
    }))
})

const buildSearchParams = () => {
  const params = {
    reservation_date: searchForm.reservation_date,
    start_time: searchForm.start_hour,
    end_time: endTime.value
  }
  if (typeof searchForm.has_power === 'boolean') params.has_power = searchForm.has_power
  if (typeof searchForm.is_window === 'boolean') params.is_window = searchForm.is_window
  return params
}

const validateSearchForm = () => {
  if (!searchForm.reservation_date || !searchForm.start_hour || !searchForm.duration_hours) {
    ElMessage.warning('请先完整填写预约日期和时间')
    return false
  }
  const [hourText] = searchForm.start_hour.split(':')
  if (Number(hourText) + Number(searchForm.duration_hours) >= 24) {
    ElMessage.warning('预约结束时间不能跨到次日，请缩短时长或调整开始时间')
    return false
  }
  return true
}

const fetchAvailableSeats = async () => {
  if (!validateSearchForm()) return

  searching.value = true
  try {
    const { data } = await getAvailableSeats(buildSearchParams())
    availableSeats.value = data?.data || []
  } catch (error) {
    ElMessage.error(error?.response?.data?.message || '获取可预约座位失败')
  } finally {
    searching.value = false
  }
}

const fetchHistoryReservations = async () => {
  try {
    const { data } = await getMyReservations()
    historyReservations.value = data?.data || []
  } catch (error) {
    ElMessage.error(error?.response?.data?.message || '获取历史预约失败')
  }
}

const handleReserve = async (seat) => {
  if (!validateSearchForm()) return

  ElMessageBox.confirm(
    `确认预约 ${seat.room_code} 的 ${seat.seat_no} 吗？\n时间：${searchForm.reservation_date} ${searchForm.start_hour.slice(0, 5)}-${endTime.value.slice(0, 5)}`,
    '确认预约',
    {
      confirmButtonText: '确认',
      cancelButtonText: '取消',
      type: 'warning'
    }
  ).then(async () => {
    reservingSeatId.value = seat.id
    try {
      await createReservation({
        seat: seat.id,
        reservation_date: searchForm.reservation_date,
        start_time: searchForm.start_hour,
        end_time: endTime.value
      })
      ElMessage.success('预约成功')
      await fetchAvailableSeats()
    } catch (error) {
      ElMessage.error(error?.response?.data?.message || '预约失败')
    } finally {
      reservingSeatId.value = null
    }
  }).catch(() => {})
}

const handleReset = () => {
  searchForm.reservation_date = formatDate(tomorrow)
  searchForm.start_hour = '08:00:00'
  searchForm.duration_hours = Math.min(2, reservationRules.max_hours)
  searchForm.has_power = undefined
  searchForm.is_window = undefined
  searchForm.room_keyword = ''
  availableSeats.value = []
}

const fetchReservationRules = async () => {
  try {
    const { data } = await getReservationRules()
    reservationRules.max_hours = data?.data?.max_hours || 4
    reservationRules.checkin_early_minutes = data?.data?.checkin_early_minutes || 15
    reservationRules.checkin_grace_minutes = data?.data?.checkin_grace_minutes || 15
    if (searchForm.duration_hours > reservationRules.max_hours) {
      searchForm.duration_hours = reservationRules.max_hours
    }
  } catch (error) {
    ElMessage.error(error?.response?.data?.message || '获取预约规则失败')
  }
}

onMounted(async () => {
  await fetchReservationRules()
  await fetchHistoryReservations()
})
</script>

<style scoped>
.reservation-page {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
}

.search-form {
  margin-top: 8px;
}

.filter-actions {
  display: flex;
  align-items: center;
  gap: 12px;
}

.tips-alert {
  margin: 4px 0;
}

.seat-card {
  height: 100%;
}

.history-card {
  border: 1px dashed #e6a23c;
}

.seat-card__top {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 12px;
}

.seat-title {
  font-size: 18px;
  font-weight: 700;
  color: #303133;
}

.seat-room {
  margin-top: 6px;
  color: #606266;
}

.seat-meta {
  display: flex;
  gap: 8px;
  margin-top: 16px;
}

.seat-remark {
  margin-top: 14px;
  color: #606266;
  min-height: 20px;
}

.history-tip {
  margin-top: 14px;
  color: #606266;
}

.reserve-button {
  margin-top: 18px;
  width: 100%;
}
</style>
