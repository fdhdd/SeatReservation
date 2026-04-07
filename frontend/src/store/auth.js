import { defineStore } from 'pinia'
import { getCurrentUser, logout as apiLogout } from '@/apis/modules/auth'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    user: null,
    accessToken: localStorage.getItem('access_token') || '',
    refreshToken: localStorage.getItem('refresh_token') || '',
    permissions: [],
    menus: [],
    isLoading: false,
    error: null,
    isInitialized: false
  }),

  getters: {
    isAuthenticated: (state) => !!state.accessToken,
    
    hasPermission: (state) => (permissionCode) => {
      return state.permissions.some(p => p.code === permissionCode)
    },
    
    hasAnyPermission: (state) => (permissionCodes) => {
      return permissionCodes.some(code => 
        state.permissions.some(p => p.code === code)
      )
    },
    
    hasAllPermissions: (state) => (permissionCodes) => {
      return permissionCodes.every(code => 
        state.permissions.some(p => p.code === code)
      )
    }
  },

  actions: {
    async initializeAuth() {
      // 应用启动时的初始化逻辑
      const token = localStorage.getItem('access_token')
      
      if (!token) {
        // 没有 token，标记为已初始化但未认证
        this.isInitialized = true
        return
      }
      
      // 有 token，尝试获取用户信息
      try {
        await this.fetchCurrentUser()
      } catch (error) {
        // token 无效或过期，清除认证信息
        this.clearAuth()
      } finally {
        this.isInitialized = true
      }
    },

    setAuth(user, accessToken, refreshToken = '') {
      this.user = user
      this.accessToken = accessToken
      if (refreshToken) {
        this.refreshToken = refreshToken
      }
      localStorage.setItem('access_token', accessToken)
      if (refreshToken) {
        localStorage.setItem('refresh_token', refreshToken)
      }
    },

    async fetchCurrentUser() {
      this.isLoading = true
      this.error = null
      try {
        const response = await getCurrentUser()
        const { data } = response.data
        
        this.user = {
          id: data.id,
          username: data.username,
          isStaff: data.is_staff,
          role: data.role
        }
        
        this.permissions = data.permissions || []
        
        return this.user
      } catch (error) {
        this.error = error.message
        throw error
      } finally {
        this.isLoading = false
      }
    },

    async logout() {
      this.isLoading = true
      this.error = null
      try {
        if (this.refreshToken) {
          await apiLogout({ refresh: this.refreshToken })
        }
      } catch (error) {
        console.error('Logout API error:', error)
      } finally {
        this.clearAuth()
        this.isLoading = false
      }
    },

    clearAuth() {
      this.user = null
      this.accessToken = ''
      this.refreshToken = ''
      this.permissions = []
      this.menus = []
      localStorage.removeItem('access_token')
      localStorage.removeItem('refresh_token')
      this.isInitialized = true  // 清空后标记为已初始化
    },

    setPermissions(permissions) {
      this.permissions = permissions
    },

    setMenus(menus) {
      this.menus = menus
    }
  }
})
