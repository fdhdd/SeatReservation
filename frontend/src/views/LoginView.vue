<template>
  <div class="login-page">
    <el-card class="login-card">
      <template #header>
        <span>自习座位预约系统 - 登录</span>
      </template>
      <el-form ref="formRef" :model="form" :rules="rules" label-width="80px">
        <el-form-item label="用户名" prop="username">
          <el-input 
            v-model="form.username" 
            placeholder="请输入用户名"
            @keyup.enter="onLogin"
          />
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input 
            v-model="form.password" 
            type="password" 
            show-password 
            placeholder="请输入密码"
            @keyup.enter="onLogin"
          />
        </el-form-item>
        <el-button type="primary" :loading="loading" class="login-btn" @click="onLogin">
          登录
        </el-button>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { useRouter } from 'vue-router'
import { login } from '@/apis/modules/auth'
import { useAuthStore } from '@/store/auth'

const router = useRouter()
const authStore = useAuthStore()
const loading = ref(false)
const formRef = ref(null)

const form = reactive({
  username: '',
  password: ''
})

const rules = {
  username: {
    required: true,
    message: '用户名不能为空',
    trigger: 'blur'
  },
  password: {
    required: true,
    message: '密码不能为空',
    trigger: 'blur'
  }
}

const onLogin = async () => {
  // 表单验证
  if (!formRef.value) return
  
  try {
    const isValid = await formRef.value.validate()
    if (!isValid) return
  } catch (error) {
    return
  }

  loading.value = true
  try {
    const { data } = await login(form)
    const { access, refresh, user } = data.data
    
    // 保存令牌和用户信息
    authStore.setAuth(user, access, refresh)
    
    // 获取用户信息（包含权限）
    await authStore.fetchCurrentUser()
    
    ElMessage.success(data.message || '登录成功')
    router.push('/')
  } catch (error) {
    const errorMsg = error?.response?.data?.message || error?.message || '登录失败'
    ElMessage.error(errorMsg)
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-page {
  min-height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.login-card {
  width: 400px;
}

.login-btn {
  width: 100%;
}
</style>
