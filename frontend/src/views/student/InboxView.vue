<template>
  <AppShell>
    <div class="inbox-page">
      <el-card>
        <template #header>
          <div class="card-header">
            <span>收件箱</span>
            <div class="header-actions">
              <el-switch v-model="unreadOnly" inline-prompt active-text="未读" inactive-text="全部" @change="fetchInbox" />
              <el-button :loading="loading" @click="fetchInbox">刷新</el-button>
            </div>
          </div>
        </template>

        <el-empty v-if="!loading && inboxList.length === 0" description="暂无提醒" />

        <el-timeline v-else>
          <el-timeline-item
            v-for="item in inboxList"
            :key="item.id"
            :timestamp="formatDateTime(item.created_at)"
            placement="top"
          >
            <el-card class="notice-card" :class="{ unread: !item.is_read }">
              <div class="notice-head">
                <div>
                  <div class="notice-title">{{ item.title }}</div>
                  <div class="notice-subtitle">{{ item.room_code }} · {{ item.room_name }} · {{ item.seat_no }}</div>
                </div>
                <el-tag :type="item.is_read ? 'info' : 'danger'">{{ item.is_read ? '已读' : '未读' }}</el-tag>
              </div>
              <div class="notice-content">{{ item.content }}</div>
              <div class="notice-actions">
                <el-button v-if="!item.is_read" link type="primary" @click="handleRead(item)">标记已读</el-button>
                <el-button link @click="router.push('/reservations/my')">查看我的预约</el-button>
              </div>
            </el-card>
          </el-timeline-item>
        </el-timeline>
      </el-card>
    </div>
  </AppShell>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { useRouter } from 'vue-router'

import AppShell from '@/components/AppShell.vue'
import { getInbox, markNotificationRead } from '@/apis/modules/notifications'

const router = useRouter()
const loading = ref(false)
const unreadOnly = ref(false)
const inboxList = ref([])

const fetchInbox = async () => {
  loading.value = true
  try {
    const { data } = await getInbox({ unread_only: unreadOnly.value })
    inboxList.value = data?.data || []
  } catch (error) {
    ElMessage.error(error?.response?.data?.message || '获取收件箱失败')
  } finally {
    loading.value = false
  }
}

const handleRead = async (item) => {
  try {
    await markNotificationRead(item.id)
    item.is_read = true
    ElMessage.success('已标记为已读')
  } catch (error) {
    ElMessage.error(error?.response?.data?.message || '标记已读失败')
  }
}

const formatDateTime = (value) => {
  if (!value) return '-'
  return value.replace('T', ' ').slice(0, 16)
}

onMounted(() => {
  fetchInbox()
})
</script>

<style scoped>
.inbox-page {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.card-header,
.header-actions,
.notice-head,
.notice-actions {
  display: flex;
  align-items: center;
}

.card-header,
.notice-head {
  justify-content: space-between;
}

.header-actions,
.notice-actions {
  gap: 12px;
}

.notice-card.unread {
  border-left: 4px solid #f56c6c;
}

.notice-title {
  font-size: 16px;
  font-weight: 700;
}

.notice-subtitle,
.notice-content {
  color: #606266;
}

.notice-subtitle {
  margin-top: 6px;
}

.notice-content {
  margin-top: 14px;
  line-height: 1.6;
}

.notice-actions {
  margin-top: 14px;
}
</style>
