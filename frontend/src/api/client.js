
const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000/api'

function getErrorMessage(data) {
  if (!data) {
    return 'Something went wrong. Please try again.'
  }

  if (typeof data.detail === 'string') {
    return data.detail
  }

  if (Array.isArray(data.non_field_errors)) {
    return data.non_field_errors.join(', ')
  }

  const messages = Object.entries(data)
    .flatMap(([field, errors]) => {
      if (field === 'detail') return []

      const errorList = Array.isArray(errors) ? errors : [errors]

      return errorList
        .filter(error => typeof error === 'string')
        .map(error => `${field}: ${error}`)
    })

  return messages.length
    ? messages.join(' ')
    : 'Something went wrong. Please try again.'
}

async function apiRequest(endpoint, options = {}) {
  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options.headers,
    },
  })

  const data = await response.json().catch(() => null)

  if (!response.ok) {
    throw new Error(getErrorMessage(data))
  }

  return data
}

export default apiRequest
