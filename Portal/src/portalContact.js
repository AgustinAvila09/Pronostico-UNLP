import { onBeforeUnmount, onMounted, shallowRef } from 'vue'
import { apiRequest } from './api/http.js'

function socialUrl(value, domains) {
  if (!value) return ''
  try {
    const url = new URL(value)
    const allowed = domains.some(domain => url.hostname === domain || url.hostname.endsWith('.' + domain))
    return allowed && ['http:', 'https:'].includes(url.protocol) && !url.username && !url.password
      ? url.href
      : ''
  } catch {
    return ''
  }
}

function normalizeContact(data) {
  const email = data.email?.trim() || ''
  const validEmail = /^[^\s@?#]+@[^\s@?#]+\.[^\s@?#]+$/.test(email)
  return {
    email: validEmail ? email : '',
    emailHref: validEmail ? 'mailto:' + encodeURIComponent(email).replace('%40', '@') : '',
    instagramUrl: socialUrl(data.instagram_url, ['instagram.com']),
    youtubeUrl: socialUrl(data.youtube_url, ['youtube.com', 'youtu.be']),
  }
}

// Una consulta por vista para compartir la misma configuración entre el formulario y el pie.
export function usePortalContact() {
  const contact = shallowRef({ loading: true })
  const controller = new AbortController()

  onMounted(async () => {
    try {
      const data = await apiRequest('/settings/contact', { signal: controller.signal, cache: 'no-store' })
      contact.value = normalizeContact(data)
    } catch {
      if (!controller.signal.aborted) contact.value = { error: true }
    }
  })
  onBeforeUnmount(() => controller.abort())
  return contact
}
