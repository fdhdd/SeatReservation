import http from '../http'

/**
 * 用户登录接口
 * @param {Object} payload - { username, password }
 * @returns {Promise}
 */
export function login(payload) {
  return http.post('/auth/login/', payload)
}

/**
 * 用户登出接口
 * @param {Object} payload - { refresh }
 * @returns {Promise}
 */
export function logout(payload) {
  return http.post('/auth/logout/', payload)
}

/**
 * 获取当前用户信息接口
 * @returns {Promise}
 */
export function getCurrentUser() {
  return http.get('/auth/me/')
}

/**
 * 刷新令牌接口
 * @param {Object} payload - { refresh }
 * @returns {Promise}
 */
export function refreshToken(payload) {
  return http.post('/auth/refresh/', payload)
}

/**
 * 获取动态菜单接口
 * @returns {Promise}
 */
export function getMenus() {
  return http.get('/auth/menu/')
}

/**
 * 获取当前用户权限列表接口
 * @returns {Promise}
 */
export function getPermissions() {
  return http.get('/auth/permissions/')
}
