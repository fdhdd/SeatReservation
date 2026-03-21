import http from '../http'

// 权限管理接口
export function getPermissionList(params) {
  return http.get('/rbac/permissions/', { params })
}

export function createPermission(payload) {
  return http.post('/rbac/permissions/', payload)
}

export function updatePermission(id, payload) {
  return http.put(`/rbac/permissions/${id}/`, payload)
}

export function deletePermission(id) {
  return http.delete(`/rbac/permissions/${id}/`)
}

// 角色管理接口
export function getRoleList(params) {
  return http.get('/rbac/roles/', { params })
}

export function createRole(payload) {
  return http.post('/rbac/roles/', payload)
}

export function updateRole(id, payload) {
  return http.put(`/rbac/roles/${id}/`, payload)
}

export function deleteRole(id) {
  return http.delete(`/rbac/roles/${id}/`)
}

export function getRolePermissions(id) {
  return http.get(`/rbac/roles/${id}/permissions/`)
}

export function bindRolePermissions(id, payload) {
  return http.post(`/rbac/roles/${id}/bind_permissions/`, payload)
}

// 用户角色管理接口
export function getUserRoleList(params) {
  return http.get('/rbac/user-roles/', { params })
}

export function assignUserRole(payload) {
  return http.post('/rbac/user-roles/', payload)
}

export function updateUserRole(id, payload) {
  return http.put(`/rbac/user-roles/${id}/`, payload)
}

export function deleteUserRole(id) {
  return http.delete(`/rbac/user-roles/${id}/`)
}

// 用户管理接口
export function getUserList(params) {
  return http.get('/rbac/users/', { params })
}

export function createUser(payload) {
  return http.post('/rbac/users/', payload)
}

export function updateUser(id, payload) {
  return http.put(`/rbac/users/${id}/`, payload)
}

export function deleteUser(id) {
  return http.delete(`/rbac/users/${id}/`)
}

export function resetUserPassword(id, payload) {
  return http.post(`/rbac/users/${id}/reset_password/`, payload)
}
