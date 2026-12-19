import { apiRequest } from '../api/http.js'

export async function listCities(signal) {
  return apiRequest('/cities', { signal })
}

export async function createCity(city, csrfToken) {
  return apiRequest('/cities', {
    method: 'POST',
    body: city,
    csrfToken,
  })
}

export async function deleteCity(id, csrfToken) {
  await apiRequest(`/cities/${encodeURIComponent(id)}`, {
    method: 'DELETE',
    csrfToken,
  })
}
