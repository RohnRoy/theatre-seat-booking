
import apiRequest from './client'

export function createBooking(bookingData) {
  return apiRequest('/bookings/', {
    method: 'POST',
    body: JSON.stringify(bookingData),
  })
}

export function getBookingsByPhone(phoneNumber) {
  const query = new URLSearchParams({
    phone_number: phoneNumber,
  })

  return apiRequest(`/bookings/lookup/?${query.toString()}`)
}

export function cancelBooking(bookingCode, phoneNumber) {
  return apiRequest(`/bookings/${bookingCode}/cancel/`, {
    method: 'POST',
    body: JSON.stringify({
      phone_number: phoneNumber,
    }),
  })
}
