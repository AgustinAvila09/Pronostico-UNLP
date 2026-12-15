export class ApiError extends Error {
  constructor(message, { status = 0, code = 'network_error', fields = {} } = {}) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.code = code
    this.fields = fields
  }
}

const apiBaseUrl = import.meta.env.VITE_API_URL || '/api/v1'

export async function apiRequest(path, { body, csrfToken, headers = {}, ...options } = {}) {
  const requestHeaders = new Headers(headers)

  if (csrfToken) {
    requestHeaders.set('X-CSRF-Token', csrfToken)
  }

  if (body !== undefined && !(body instanceof FormData)) {
    requestHeaders.set('Content-Type', 'application/json')
  }

  let response

  try {
    response = await fetch(`${apiBaseUrl}${path}`, {
      ...options,
      credentials: 'include',
      headers: requestHeaders,
      body: body === undefined || body instanceof FormData ? body : JSON.stringify(body),
    })
  } catch {
    throw new ApiError('No pudimos conectar con el servidor. Intentá nuevamente.')
  }

  const payload = response.status === 204
    ? null
    : await response.json().catch(() => null)

  if (!response.ok) {
    throw new ApiError(
      payload?.message || 'No pudimos completar la solicitud.',
      {
        status: response.status,
        code: payload?.error || 'request_error',
        fields: payload?.fields || {},
      },
    )
  }

  return payload
}
