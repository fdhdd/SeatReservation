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
    error: null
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
    },

    setPermissions(permissions) {
      this.permissions = permissions
    },

    setMenus(menus) {
      this.menus = menus
    }
  }
})
