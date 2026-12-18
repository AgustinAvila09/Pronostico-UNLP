import { apiRequest } from '../api/http.js'

export async function listForecasters({ page = 1, perPage = 15 } = {}, signal) {
  const params = new URLSearchParams({ page: String(page), per_page: String(perPage) })
  return apiRequest(`/users?${params}`, { signal })
}

export async function createForecaster(forecaster, csrfToken) {
  return apiRequest('/users', {
    method: 'POST',
    body: forecaster,
    csrfToken,
  })
}

export async function deleteForecaster(id, csrfToken) {
  await apiRequest(`/users/${encodeURIComponent(id)}`, {
    method: 'DELETE',
    csrfToken,
  })
}
