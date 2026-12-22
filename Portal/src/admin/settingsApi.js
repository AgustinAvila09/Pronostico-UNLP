import { apiRequest } from '../api/http.js'

export async function getContactSettings(signal) {
  return apiRequest('/settings/contact', { signal })
}

export async function updateContactSettings(settings, csrfToken) {
  return apiRequest('/settings/contact', {
    method: 'PUT',
    body: settings,
    csrfToken,
  })
}
