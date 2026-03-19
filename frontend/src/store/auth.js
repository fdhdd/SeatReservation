import { defineStore } from 'pinia'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    user: null,
    accessToken: localStorage.getItem('access_token') || ''
  }),
  actions: {
    setAuth(user, accessToken) {
      this.user = user
      this.accessToken = accessToken
      localStorage.setItem('access_token', accessToken)
    },
    logout() {
      this.user = null
      this.accessToken = ''
      localStorage.removeItem('access_token')
    }
  }
})
