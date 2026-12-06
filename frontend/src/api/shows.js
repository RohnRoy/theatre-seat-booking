
import apiRequest from './client'

export function getShows(theatreId = null) {
  const query = theatreId
    ? `?theatre_id=${encodeURIComponent(theatreId)}`
    : ''

  return apiRequest(`/shows/${query}`)
}

export function getShow(showId) {
  return apiRequest(`/shows/${showId}/`)
}
