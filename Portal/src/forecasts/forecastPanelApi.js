import { apiRequest } from '../api/http.js'

function normalizeListItem(item) {
  return {
    id: String(item.id),
    publicationAt: `${item.publication_date}T${item.publication_time}:00-03:00`,
    createdAt: item.created_at,
    forecaster: item.created_by?.name || '—',
    city: item.city.name,
    published: item.status === 'published',
  }
}

export async function listForecasts({ page = 1, perPage = 4 } = {}, signal) {
  const params = new URLSearchParams({ page: String(page), per_page: String(perPage) })
  const result = await apiRequest(`/forecasts?${params}`, { signal })
  return {
    items: result.items.map(normalizeListItem),
    total: result.total,
    page: result.page,
    perPage: result.per_page,
  }
}

export async function deleteForecast(id, csrfToken) {
  await apiRequest(`/forecasts/${encodeURIComponent(id)}`, {
    method: 'DELETE',
    csrfToken,
  })
}

export async function listCities(signal) {
  const result = await apiRequest('/cities', { signal })
  return result.items
}

export async function saveForecast(id, forecast, csrfToken) {
  return apiRequest(id ? `/forecasts/${encodeURIComponent(id)}` : '/forecasts', {
    method: id ? 'PUT' : 'POST',
    body: forecast,
    csrfToken,
  })
}
