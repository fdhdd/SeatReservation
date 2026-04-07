<template>
  <router-view v-if="authStore.isInitialized || route.path === '/login'" />
  <div v-else class="loading-container">
    <el-icon class="is-loading" :size="40"><Loading /></el-icon>
    <p>初始化认证信息...</p>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { useAuthStore } from '@/store/auth'
import { Loading } from '@element-plus/icons-vue'

const route = useRoute()
const authStore = useAuthStore()

onMounted(async () => {
  // 应用启动时初始化认证状态
  await authStore.initializeAuth()
})
</script>

<style scoped>
.loading-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100vh;
  background-color: #f0f2f5;
}

.loading-container p {
  margin-top: 16px;
  color: #606266;
}
</style>
