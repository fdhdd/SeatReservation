<template>
  <div class="app-shell-page">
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
            <el-icon class="el-icon--right"><ArrowDown /></el-icon>
            <template #dropdown>
              <el-dropdown-item command="logout">退出登录</el-dropdown-item>
            </template>
          </el-dropdown>
        </div>
      </el-header>

      <el-container>
        <el-aside width="220px" class="app-sidebar">
          <el-menu :default-active="activeMenu" router>
            <el-menu-item v-for="item in visibleMenus" :key="item.index" :index="item.index">
              <span>{{ item.label }}</span>
            </el-menu-item>
          </el-menu>
        </el-aside>

        <el-main class="app-main">
          <slot />
        </el-main>
      </el-container>
    </el-container>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { ArrowDown } from '@element-plus/icons-vue'
import { useRoute, useRouter } from 'vue-router'

import { useAuthStore } from '@/store/auth'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

const menuItems = computed(() => [
  { index: '/', label: '仪表板', visible: true },
  { index: '/notifications/inbox', label: '收件箱', visible: authStore.hasPermission('reservation.view') },
  { index: '/reservations/select', label: '预约选座', visible: authStore.hasPermission('reservation.view') },
  { index: '/reservations/my', label: '我的预约', visible: authStore.hasPermission('reservation.view') },
  { index: '/reservations/list', label: '预约总览', visible: authStore.hasPermission('reservation.manage') },
  { index: '/admin/users', label: '用户管理', visible: authStore.hasPermission('user.manage') },
  { index: '/admin/roles', label: '角色管理', visible: authStore.hasPermission('role.manage') },
  { index: '/admin/permissions', label: '权限管理', visible: authStore.hasPermission('permission.manage') },
  { index: '/resources/rooms', label: '自习室管理', visible: authStore.hasPermission('room.manage') },
  { index: '/resources/seats', label: '座位管理', visible: authStore.hasPermission('seat.manage') }
])

const visibleMenus = computed(() => menuItems.value.filter(item => item.visible))
const activeMenu = computed(() => route.path)

const handleCommand = async (command) => {
  if (command !== 'logout') return

  ElMessageBox.confirm('确定要退出登录吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await authStore.logout()
      ElMessage.success('登出成功')
      router.push('/login')
    } catch {
      ElMessage.error('登出失败')
    }
  }).catch(() => {})
}
</script>

<style scoped>
.app-shell-page {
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
</style>
