import http from '../http'

export function getViolationUsers(params) {
  return http.get('/violations/users/', { params })
}

export function freezeViolationUser(userId) {
  return http.post(`/violations/users/${userId}/freeze/`)
}

export function unfreezeViolationUser(userId) {
  return http.post(`/violations/users/${userId}/unfreeze/`)
}
