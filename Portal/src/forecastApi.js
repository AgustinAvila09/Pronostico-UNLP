import { forecastCities, sampleForecasts } from './forecastFixture.js'
import { useNewsMocks } from './newsApi.js'
import { listMockForecasts } from './forecasts/forecastListMock.js'
import { apiRequest } from './api/http.js'

const periodLabels = {
  madrugada: 'Madrugada',
  manana: 'Mañana',
  tarde: 'Tarde',
  noche: 'Noche',
  madrugada_manana: 'Madrugada / Mañana',
  tarde_noche: 'Tarde / Noche',
}

const icons = {
  despejado: '☀️',
  'ligeramente nublado': '🌤️',
  'algo nublado': '⛅',
  'parcialmente nublado': '🌥️',
  cubierto: '☁️',
  neblinas: '🌫️',
  nieblas: '🌫️',
  lluvias: '🌧️',
  'lluvias aisladas': '🌧️',
  lloviznas: '🌧️',
  'lluvias y tormentas': '⛈️',
  'lluvias y tormentas aisladas': '⛈️',
  'tormentas aisladas': '🌩️',
}
const clearSky = ['despejado', 'ligeramente nublado']
const nightPeriods = ['madrugada', 'noche']

const probabilityLabels = {
  0: '0 %',
  '0-10': '0 a 10 %',
  '10-40': '10 a 40 %',
  '40-70': '40 a 70 %',
  '70-100': '70 a 100 %',
}

const timeZone = 'America/Argentina/Buenos_Aires'
const weekday = new Intl.DateTimeFormat('es-AR', { weekday: 'long', timeZone: 'UTC' })
const localTime = new Intl.DateTimeFormat('es-AR', { hour: '2-digit', minute: '2-digit', hourCycle: 'h23', timeZone })
const localDate = new Intl.DateTimeFormat('en-CA', { year: 'numeric', month: '2-digit', day: '2-digit', timeZone })

function capitalize(text) {
  return text.charAt(0).toUpperCase() + text.slice(1)
}

function dayLabel(date, now) {
  const today = localDate.format(now)
  const name = capitalize(weekday.format(new Date(date)))
  const distance = Math.round((new Date(date) - new Date(today)) / 86_400_000)
  return { 0: `Hoy — ${name}`, 1: `Mañana — ${name}` }[distance] ?? name
}

function toPeriod(slot) {
  const night = nightPeriods.includes(slot.period) && clearSky.includes(slot.condition)
  return {
    label: periodLabels[slot.period],
    icon: night ? '🌙' : icons[slot.condition],
    sky: capitalize(slot.condition),
    temperature: slot.temperature,
    wind: `${capitalize(slot.wind.intensity)} del ${slot.wind.direction}`,
    gusts: slot.wind.gusts_kmh,
    precipitation: probabilityLabels[slot.precipitation_probability],
  }
}

// Convierte la respuesta de la API (Docs/api.md) a lo que dibuja ForecastPlate.
export function toPlate(forecast, now = new Date()) {
  const split = forecast.city.splits_urban_suburban
  return {
    issuedAt: forecast.publication_time,
    updatedAt: forecast.updated_at && localTime.format(new Date(forecast.updated_at)),
    days: forecast.days.map(({ day, date, slots }) => {
      const temperatures = forecast.daily_temperatures.find(item => item.day === day)
      return {
        label: dayLabel(date, now),
        date,
        min: split ? temperatures.min_urban : temperatures.min,
        max: split ? temperatures.max_urban : temperatures.max,
        suburban: split ? { min: temperatures.min_suburban, max: temperatures.max_suburban } : undefined,
        periods: slots.map(toPeriod),
      }
    }),
  }
}

async function fetchItems(path, signal) {
  const response = await fetch('/api/v1' + path, { signal })
  if (!response.ok) throw new Error('No pudimos cargar los pronósticos.')
  return (await response.json()).items
}

export async function getForecast(id, signal) {
  if (!/^[0-9]+$/.test(id)) return null
  const response = await fetch(`/api/v1/forecasts/${id}`, { credentials: 'include', signal })
  if (response.status === 404) return null
  if (!response.ok) throw new Error('No pudimos cargar el pronóstico.')
  return response.json()
}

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

export async function getHomeForecasts(signal) {
  if (useNewsMocks) return { cities: forecastCities, forecasts: sampleForecasts }
  const [cities, items] = await Promise.all([
    fetchItems('/cities', signal),
    fetchItems('/forecasts/public', signal),
  ])
  return {
    cities,
    forecasts: Object.fromEntries(items.map(item => [item.city.id, toPlate(item)])),
  }
}
