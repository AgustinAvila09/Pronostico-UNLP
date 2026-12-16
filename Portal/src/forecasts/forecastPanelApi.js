import { useNewsMocks } from '../newsApi.js'
import { apiRequest } from '../api/http.js'
import { listMockForecasts } from './forecastListMock.js'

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
  if (useNewsMocks) {
    const items = (await listMockForecasts())
      .sort((first, second) => Date.parse(second.publicationAt) - Date.parse(first.publicationAt))
    const start = (page - 1) * perPage
    return {
      items: items.slice(start, start + perPage),
      total: items.length,
      page,
      perPage,
    }
  }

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
  if (useNewsMocks) return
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
