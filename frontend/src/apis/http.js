import axios from 'axios'

const http = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL,
  timeout: 15000
})

// 请求拦截器 - 注入授权令牌
http.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// 响应拦截器 - 处理认证错误和令牌刷新
let isRefreshing = false
let failedQueue = []

const processQueue = (error, token = null) => {
  failedQueue.forEach(prom => {
    if (error) {
      prom.reject(error)
    } else {
      prom.resolve(token)
    }
  })
  isRefreshing = false
  failedQueue = []
}

http.interceptors.response.use(
  (response) => response,
  (error) => {
    const originalRequest = error.config

    // 特殊处理：对 /auth/me/ 和 /auth/refresh/ 的 401 错误不重试
    if (error?.response?.status === 401 && (originalRequest.url.includes('/auth/me/') || originalRequest.url.includes('/auth/refresh/'))) {
      localStorage.removeItem('access_token')
      localStorage.removeItem('refresh_token')
      return Promise.reject(error)
    }

    if (error?.response?.status === 401 && !originalRequest._retry) {
      // 避免无限循环
      if (isRefreshing) {
        return new Promise((resolve, reject) => {
          failedQueue.push({ resolve, reject })
        }).then((token) => {
          originalRequest.headers['Authorization'] = `Bearer ${token}`
          return http(originalRequest)
        })
      }

      originalRequest._retry = true
      isRefreshing = true

      const refreshToken = localStorage.getItem('refresh_token')
      
      if (!refreshToken) {
        // 没有刷新令牌，清除认证信息
        localStorage.removeItem('access_token')
        localStorage.removeItem('refresh_token')
        processQueue(error, null)
        return Promise.reject(error)
      }

      return http
        .post('/auth/refresh/', { refresh: refreshToken })
        .then((response) => {
          const { access } = response.data.data
          localStorage.setItem('access_token', access)
          http.defaults.headers.common['Authorization'] = `Bearer ${access}`
          originalRequest.headers['Authorization'] = `Bearer ${access}`
          processQueue(null, access)
          return http(originalRequest)
        })
        .catch((err) => {
          processQueue(err, null)
          localStorage.removeItem('access_token')
          localStorage.removeItem('refresh_token')
          return Promise.reject(err)
        })
    }

    return Promise.reject(error)
  }
)

export default http
