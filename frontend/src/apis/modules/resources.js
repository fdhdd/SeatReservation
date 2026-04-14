import http from '../http'

export function getRoomList(params) {
  return http.get('/resources/rooms/', { params })
}

export function createRoom(payload) {
  return http.post('/resources/rooms/', payload)
}

export function updateRoom(id, payload) {
  return http.put(`/resources/rooms/${id}/`, payload)
}

export function deleteRoom(id) {
  return http.delete(`/resources/rooms/${id}/`)
}

export function importRoomCsv(formData) {
  return http.post('/resources/rooms/import_csv/', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

export function getSeatList(params) {
  return http.get('/resources/seats/', { params })
}

export function createSeat(payload) {
  return http.post('/resources/seats/', payload)
}

export function updateSeat(id, payload) {
  return http.put(`/resources/seats/${id}/`, payload)
}

export function deleteSeat(id) {
  return http.delete(`/resources/seats/${id}/`)
}

export function importSeatCsv(formData) {
  return http.post('/resources/seats/import_csv/', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}