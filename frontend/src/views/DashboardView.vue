<template>
  <div class="dashboard-page">
    <el-container>
      <el-header class="app-header">
        <div class="header-left">
          <span class="app-title">自习座位预约系统</span>
        </div>
        <div class="header-right">
          <span v-if="authStore.user" class="user-info">
            欢迎, {{ authStore.user.username }}
          </span>
          <el-dropdown @command="handleCommand">
            <el-icon class="el-icon--right"><arrow-down /></el-icon>
            <template #dropdown>
              <el-dropdown-item command="logout">退出登录</el-dropdown-item>
            </template>
          </el-dropdown>
        </div>
      </el-header>

      <el-container>
        <el-aside width="200px" class="app-sidebar">
          <el-menu :default-active="activeMenu" router>
            <el-menu-item index="/">
              <span>仪表板</span>
            </el-menu-item>
            <el-menu-item v-if="authStore.hasPermission('user.manage')" index="/admin/users">
              <span>用户管理</span>
            </el-menu-item>
            <el-menu-item v-if="authStore.hasPermission('role.manage')" index="/admin/roles">
              <span>角色管理</span>
            </el-menu-item>
            <el-menu-item v-if="authStore.hasPermission('permission.manage')" index="/admin/permissions">
              <span>权限管理</span>
            </el-menu-item>
            <el-menu-item v-if="authStore.hasPermission('room.manage')" index="/resources/rooms">
              <span>自习室管理</span>
            </el-menu-item>
            <el-menu-item v-if="authStore.hasPermission('seat.manage')" index="/resources/seats">
              <span>座位管理</span>
            </el-menu-item>
          </el-menu>
        </el-aside>

        <el-main class="app-main">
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
        </el-main>
      </el-container>
    </el-container>
  </div>
</template>

<script setup>
import { computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/store/auth'
import { ArrowDown } from '@element-plus/icons-vue'

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()
const activeMenu = computed(() => route.path)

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

const handleCommand = async (command) => {
  if (command === 'logout') {
    ElMessageBox.confirm('确定要退出登录吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    }).then(async () => {
      try {
        await authStore.logout()
        ElMessage.success('登出成功')
        router.push('/login')
      } catch (error) {
        ElMessage.error('登出失败')
      }
    }).catch(() => {})
  }
}
</script>

<style scoped>
.dashboard-page {
  height: 100%;
}

.app-header {
  background-color: #409eff;
  color: white;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 20px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.header-left .app-title {
  font-size: 18px;
  font-weight: bold;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 20px;
}

.user-info {
  font-size: 14px;
}

.app-sidebar {
  background-color: #f5f7fa;
  border-right: 1px solid #e6e6e6;
}

.app-main {
  background-color: #f5f7fa;
  padding: 24px;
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
</style>
