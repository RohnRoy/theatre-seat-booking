
import apiRequest from './client'

export function getTheatres() {
  return apiRequest('/theatres/')
}

export function getTheatre(theatreId) {
  return apiRequest(`/theatres/${theatreId}/`)
}
