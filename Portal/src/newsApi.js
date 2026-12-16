import { ref, shallowRef, watch } from 'vue'
import { summarizeNews } from './newsFixture.js'
import { getDemoNews } from './newsDrafts.js'

export const useNewsMocks = import.meta.env.VITE_USE_MOCKS === undefined
  ? import.meta.env.DEV
  : import.meta.env.VITE_USE_MOCKS === 'true'

async function fetchNews(path, signal) {
  const response = await fetch('/api/v1/news' + path, { signal })
  if (response.status === 404 && path.startsWith('/')) return null
  if (!response.ok) throw new Error('No pudimos cargar las noticias.')
  return response.json()
}

export async function saveNews({ id, title, bodyHtml, coverFile, gallery, csrfToken }) {
  const form = new FormData()
  if (coverFile) form.append('cover', coverFile)
  const images = gallery.map((image, index) => {
    if (!image.file) return { existing_index: image.existingIndex, alt: image.alt }
    const part = `gallery_${index}`
    form.append(part, image.file)
    return { file: part, alt: image.alt }
  })
  form.append('data', JSON.stringify({ title, body_html: bodyHtml, gallery: images }))
  const response = await fetch(id ? `/api/v1/news/${encodeURIComponent(id)}` : '/api/v1/news', {
    method: id ? 'PUT' : 'POST',
    credentials: 'include',
    headers: { 'X-CSRF-Token': csrfToken ?? '' },
    body: form,
  })
  if (!response.ok) {
    const payload = await response.json().catch(() => null)
    const error = new Error(payload?.message ?? 'No pudimos guardar la noticia.')
    error.fields = payload?.fields ?? {}
    throw error
  }
}

export async function changeNews(id, action, csrfToken, payload) {
  const path = `/api/v1/news/${encodeURIComponent(id)}`
  const deleting = action === 'delete'
  const response = await fetch(deleting ? path : `${path}/${action}`, {
    method: deleting ? 'DELETE' : 'PATCH',
    credentials: 'include',
    headers: {
      'X-CSRF-Token': csrfToken ?? '',
      ...(deleting ? {} : { 'Content-Type': 'application/json' }),
    },
    body: deleting ? undefined : JSON.stringify(payload),
  })
  if (!response.ok) {
    const result = await response.json().catch(() => null)
    if (response.status === 409 && result?.error === 'pinned_conflict') {
      return { conflict: result.fields }
    }
    throw new Error(result?.message ?? 'No pudimos actualizar la noticia.')
  }
  return {}
}

function normalize(item) {
  return {
    ...item,
    id: String(item.id),
    cover: item.cover_url,
    bodyHtml: item.body_html,
    date: item.created_at,
    gallery: item.gallery ?? [],
    updatedBy: item.updated_by,
    updatedAt: item.updated_at,
  }
}

export async function listNews({ page = 1, perPage = 15, filter } = {}, signal) {
  if (useNewsMocks) {
    const itemsByDate = getDemoNews()
    const matching = filter ? itemsByDate.filter(item => item[filter]) : itemsByDate
    const start = (page - 1) * perPage
    const items = matching.slice(start, start + perPage).map(item => ({
      ...item,
      summary: summarizeNews(item.body, 150),
    }))
    return { items, total: matching.length }
  }
  const params = new URLSearchParams({ page, per_page: perPage })
  if (filter) params.set(filter, 'true')
  const result = await fetchNews('?' + params, signal)
  return { items: result.items.map(normalize), total: result.total }
}

export async function getNews(id, signal) {
  if (useNewsMocks) {
    return getDemoNews().find(item => item.id === id) ?? null
  }
  if (!/^[0-9]+$/.test(id)) return null
  const result = await fetchNews('/' + id, signal)
  return result && normalize(result)
}

export async function getHomeNews(signal) {
  const [first, pinned] = await Promise.all([
    listNews({ filter: 'featured' }, signal),
    listNews({ filter: 'pinned', perPage: 1 }, signal),
  ])
  const featured = first.items
  for (let page = 2; page <= Math.ceil(first.total / 15); page++) {
    const next = await listNews({ page, filter: 'featured' }, signal)
    featured.push(...next.items)
  }
  return { featured, pinned: pinned.items[0] }
}

export function useNewsRequest(source, load) {
  const data = shallowRef(null)
  const loading = ref(true)
  const error = ref(false)
  const revision = ref(0)

  watch([source, revision], async ([value], previous, onCleanup) => {
    const controller = new AbortController()
    onCleanup(() => controller.abort())
    data.value = null
    loading.value = true
    error.value = false
    try {
      const result = await load(value, controller.signal)
      if (!controller.signal.aborted) data.value = result
    } catch {
      if (!controller.signal.aborted) error.value = true
    } finally {
      if (!controller.signal.aborted) loading.value = false
    }
  }, { immediate: true })

  return { data, loading, error, reload: () => { revision.value++ } }
}
