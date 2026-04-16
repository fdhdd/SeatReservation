import http from '../http'

export function getInbox(params) {
  return http.get('/notifications/', { params })
}

export function markNotificationRead(id) {
  return http.post(`/notifications/${id}/read/`)
}
