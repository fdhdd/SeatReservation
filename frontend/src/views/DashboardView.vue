<template>
  <AppShell>
    <div class="dashboard-page">
      <el-card class="dashboard-card">
            <template #header>
              <span>概览</span>
            </template>

            <!-- 用户信息卡片 -->
            <el-row :gutter="20" class="dashboard-row">
              <el-col :span="12">
                <div class="info-card">
                  <h3>用户信息</h3>
                  <div class="info-item">
                    <span class="label">用户名:</span>
                    <span class="value">{{ authStore.user?.username || '加载中...' }}</span>
                  </div>
                  <div class="info-item">
                    <span class="label">用户ID:</span>
                    <span class="value">{{ authStore.user?.id || '-' }}</span>
                  </div>
                  <div class="info-item">
                    <span class="label">角色:</span>
                    <span class="value">{{ authStore.user?.role?.name || '未分配' }}</span>
                  </div>
                </div>
              </el-col>

              <!-- 权限信息卡片 -->
              <el-col :span="12">
                <div class="info-card">
                  <h3>权限列表</h3>
                  <div v-if="authStore.permissions.length > 0" class="permissions-list">
                    <el-tag v-for="perm in authStore.permissions.slice(0, 5)" :key="perm.code">
                      {{ perm.name }}
                    </el-tag>
                    <el-tag v-if="authStore.permissions.length > 5" type="info">
                      +{{ authStore.permissions.length - 5 }}
                    </el-tag>
                  </div>
                  <div v-else>暂无权限</div>
                </div>
              </el-col>
            </el-row>
          </el-card>

      <el-row v-if="authStore.hasPermission('reservation.view')" :gutter="20" class="dashboard-row">
        <el-col :xs="24" :md="12">
          <el-card class="quick-card" shadow="hover" @click="router.push('/reservations/select')">
            <h3>预约选座</h3>
            <p>按日期、时间、电源和靠窗条件筛选可预约座位。</p>
          </el-card>
        </el-col>
        <el-col :xs="24" :md="12">
          <el-card class="quick-card" shadow="hover" @click="router.push('/reservations/my')">
            <h3>我的预约</h3>
            <p>查看自己当前的预约记录，并对未开始的预约执行取消。</p>
          </el-card>
        </el-col>
        <el-col :xs="24" :md="12">
          <el-card class="quick-card" shadow="hover" @click="router.push('/notifications/inbox')">
            <h3>收件箱</h3>
            <p>查看预约开始前提醒、签到提醒和超时取消通知。</p>
          </el-card>
        </el-col>
      </el-row>
    </div>

    <!-- 智能助手聊天框 - 仅学生端显示 -->
    <div v-if="isStudent" style="display: flex; justify-content: flex-end; margin-top: 32px;">
      <ChatWidget />
    </div>
  </AppShell>
</template>

<script setup>
import { onMounted, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { useRouter } from 'vue-router'

import AppShell from '@/components/AppShell.vue'
import ChatWidget from '@/components/ChatWidget.vue'
import { useAuthStore } from '@/store/auth'

const router = useRouter()
const authStore = useAuthStore()

// 仅学生端显示智能助手（有预约查看权限但无用户管理权限）
const isStudent = computed(() =>
  authStore.hasPermission('reservation.view') && !authStore.hasPermission('user.manage')
)

onMounted(async () => {
  // 如果还没有获取用户信息，则获取
  if (!authStore.user) {
    try {
      await authStore.fetchCurrentUser()
    } catch (error) {
      ElMessage.error('获取用户信息失败，请重新登录')
      router.push('/login')
    }
  }
})
</script>

<style scoped>
.dashboard-page {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.dashboard-card {
  margin-bottom: 20px;
}

.dashboard-row {
  margin-bottom: 20px;
}

.info-card {
  background-color: white;
  padding: 20px;
  border-radius: 4px;
  border: 1px solid #e6e6e6;
}

.info-card h3 {
  margin: 0 0 16px 0;
  color: #303133;
  font-size: 16px;
}

.info-item {
  display: flex;
  justify-content: space-between;
  padding: 8px 0;
  border-bottom: 1px solid #f0f0f0;
}

.info-item:last-child {
  border-bottom: none;
}

.info-item .label {
  font-weight: 500;
  color: #606266;
}

.info-item .value {
  color: #303133;
}

.permissions-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.info-card p {
  margin: 8px 0;
  line-height: 1.6;
  color: #606266;
}

.info-card p strong {
  color: #303133;
}

.quick-card {
  cursor: pointer;
  transition: transform 0.18s ease, box-shadow 0.18s ease;
}

.quick-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 10px 24px rgba(64, 158, 255, 0.12);
}

.quick-card h3 {
  margin: 0 0 10px;
}

.quick-card p {
  margin: 0;
  color: #606266;
  line-height: 1.6;
}
</style>
