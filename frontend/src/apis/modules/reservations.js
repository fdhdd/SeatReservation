import http from '../http'

export function getAvailableSeats(params) {
  return http.get('/reservations/available-seats/', { params })
}

export function getReservationRules() {
  return http.get('/reservations/rules/')
}

export function createReservation(payload) {
  return http.post('/reservations/', payload)
}

export function getMyReservations(params) {
  return http.get('/reservations/my/', { params })
}

export function getReservationList(params) {
  return http.get('/reservations/', { params })
}

export function getReservationStats(params) {
  return http.get('/reservations/stats/', { params })
}

export function cancelReservation(id) {
  return http.post(`/reservations/${id}/cancel/`)
}

export function checkInReservation(id) {
  return http.post(`/reservations/${id}/check-in/`)
}
