<script setup>
import { computed, onBeforeUnmount, ref, watch } from 'vue'
import { deleteForecast, listForecasts } from '../../forecasts/forecastPanelApi.js'
import { useSessionStore } from '../../stores/session.js'
import ForecastDownloadDialog from './ForecastDownloadDialog.vue'

const forecasts = ref([])
const total = ref(0)
const loading = ref(true)
const error = ref('')
const deleteError = ref('')
const selectedForecast = ref(null)
const deleting = ref(false)
const downloadDialogOpen = ref(false)
const downloadForecastId = ref(null)
const page = ref(1)
const pageSize = 15
const session = useSessionStore()
let requestController

const sortedForecasts = computed(() => [...forecasts.value].sort(
  (first, second) => Date.parse(second.publicationAt) - Date.parse(first.publicationAt),
))
const pageCount = computed(() => Math.max(1, Math.ceil(total.value / pageSize)))
const visibleForecasts = computed(() => sortedForecasts.value)
const firstVisible = computed(() => total.value ? (page.value - 1) * pageSize + 1 : 0)
const lastVisible = computed(() => Math.min(page.value * pageSize, total.value))
const pageNumbers = computed(() => {
  const start = Math.max(1, Math.min(page.value - 2, pageCount.value - 4))
  const end = Math.min(pageCount.value, start + 4)
  return Array.from({ length: end - start + 1 }, (_, index) => start + index)
})

const publicationDateFormatter = new Intl.DateTimeFormat('es-AR', {
  day: '2-digit',
  month: 'short',
  year: '2-digit',
  hour: '2-digit',
  minute: '2-digit',
  hourCycle: 'h23',
  timeZone: 'America/Argentina/Buenos_Aires',
})
const creationDateFormatter = new Intl.DateTimeFormat('es-AR', {
  day: '2-digit',
  month: '2-digit',
  year: 'numeric',
  hour: '2-digit',
  minute: '2-digit',
  hourCycle: 'h23',
  timeZone: 'America/Argentina/Buenos_Aires',
})

function formatPublicationDate(value) {
  const parts = Object.fromEntries(
    publicationDateFormatter.formatToParts(new Date(value)).map(({ type, value: part }) => [type, part]),
  )
  return `${parts.day}/${parts.month.replace('.', '').toUpperCase()}/${parts.year} · ${parts.hour}:${parts.minute}`
}

function formatCreationDate(value) {
  const parts = Object.fromEntries(
    creationDateFormatter.formatToParts(new Date(value)).map(({ type, value: part }) => [type, part]),
  )
  return `${parts.day}/${parts.month}/${parts.year} ${parts.hour}:${parts.minute}`
}

async function loadForecasts() {
  requestController?.abort()
  requestController = new AbortController()
  const { signal } = requestController
  loading.value = true
  error.value = ''

  try {
    const result = await listForecasts({ page: page.value, perPage: pageSize }, signal)
    if (signal.aborted) return
    forecasts.value = result.items
    total.value = result.total
    if (page.value > pageCount.value) {
      page.value = pageCount.value
      return
    }
  } catch (failure) {
    if (!signal.aborted) {
      error.value = failure.message || 'No pudimos cargar los pronósticos. Intentá nuevamente.'
    }
  } finally {
    if (!signal.aborted) loading.value = false
  }
}

async function confirmDelete() {
  if (!selectedForecast.value || deleting.value) return

  deleting.value = true
  deleteError.value = ''
  try {
    await deleteForecast(selectedForecast.value.id, session.csrfToken)
    total.value = Math.max(0, total.value - 1)
    if (page.value > pageCount.value) page.value = pageCount.value
    else await loadForecasts()
    selectedForecast.value = null
  } catch (failure) {
    deleteError.value = failure.message || 'No pudimos eliminar el pronóstico. Intentá nuevamente.'
  } finally {
    deleting.value = false
  }
}

function openDownloadDialog(id) {
  downloadForecastId.value = String(id)
  downloadDialogOpen.value = true
}

function closeDownloadDialog() {
  downloadDialogOpen.value = false
  downloadForecastId.value = null
}

async function handleExportExcel() {
  try {
    const response = await fetch('/api/forecasts/export', {
      method: 'GET',
      credentials: 'include',
    })

    const contentType = response.headers.get('content-type') || ''
    if (!response.ok || !contentType.includes('spreadsheetml')) {
      error.value = 'No pudimos exportar el archivo Excel. Verificá que el backend esté corriendo.'
      return
    }

    const blob = await response.blob()
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = 'pronosticos.xlsx'
    document.body.appendChild(link)
    link.click()
    link.remove()
    window.URL.revokeObjectURL(url)
  } catch (failure) {
    error.value = 'No pudimos exportar el archivo Excel.'
  }
}

watch(page, loadForecasts, { immediate: true })
onBeforeUnmount(() => requestController?.abort())
</script>

<template>
  <section class="forecast-list" aria-labelledby="forecast-list-title">
    <header class="forecast-list-heading">
      <div>
        <h1 id="forecast-list-title">Pronósticos</h1>
        <p>Ordenados por fecha de publicación descendente</p>
      </div>
      <div style="display: flex; gap: 0.75rem; align-items: center;">
        <button type="button" class="forecast-action" @click="handleExportExcel">
          Exportar a Excel
        </button>
        <RouterLink class="forecast-new-button" :to="{ name: 'forecast-create' }">
          + Nuevo pronóstico
        </RouterLink>
      </div>
    </header>

    <p v-if="loading" class="forecast-list-state" role="status">Cargando pronósticos…</p>

    <div v-else-if="error" class="forecast-list-state forecast-list-error" role="alert">
      <p>{{ error }}</p>
      <button type="button" class="forecast-retry-button" @click="loadForecasts">
        Reintentar
      </button>
    </div>

    <div v-else-if="!forecasts.length" class="forecast-list-state" role="status">
      Todavía no hay pronósticos cargados.
    </div>

    <template v-else-if="visibleForecasts.length">
      <div class="forecast-table-wrap">
        <table class="forecast-table">
          <thead>
            <tr>
              <th scope="col">Publicación</th>
              <th scope="col">Creación</th>
              <th scope="col">Pronosticador</th>
              <th scope="col">Ciudad</th>
              <th scope="col">Estado</th>
              <th scope="col" class="forecast-actions-heading">Acciones</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="forecast in visibleForecasts" :key="forecast.id">
              <td data-label="Publicación">{{ formatPublicationDate(forecast.publicationAt) }}</td>
              <td data-label="Creación">{{ formatCreationDate(forecast.createdAt) }}</td>
              <td data-label="Pronosticador">{{ forecast.forecaster }}</td>
              <td data-label="Ciudad">{{ forecast.city }}</td>
              <td data-label="Estado">
                <span
                  class="forecast-status"
                  :class="forecast.published ? 'forecast-status-published' : 'forecast-status-pending'"
                >
                  {{ forecast.published ? 'Publicado' : 'No publicado' }}
                </span>
              </td>
              <td data-label="Acciones">
                <div class="forecast-row-actions">
                  <RouterLink
                    class="forecast-action forecast-action-muted"
                    :to="{ name: 'forecast-preview', params: { id: forecast.id } }"
                  >
                    Previsualizar
                  </RouterLink>
                  <RouterLink
                    v-if="!forecast.published"
                    class="forecast-action"
                    :to="{ name: 'forecast-edit', params: { id: forecast.id } }"
                  >
                    Editar
                  </RouterLink>
                  <button
                    class="forecast-action forecast-action-danger"
                    type="button"
                    @click="selectedForecast = forecast"
                  >
                    Eliminar
                  </button>
                  <button
                    class="forecast-action"
                    type="button"
                    title="Descargar las placas JPG."
                    @click="openDownloadDialog(forecast.id)"
                  >
                    Descargar JPGs
                  </button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <footer class="forecast-list-footer">
        <span>Mostrando {{ firstVisible }}–{{ lastVisible }} de {{ total }} pronósticos</span>
        <nav class="forecast-pagination" aria-label="Paginación de pronósticos">
          <button
            type="button"
            aria-label="Página anterior"
            :disabled="page <= 1 || loading"
            @click="page -= 1"
          >
            ‹
          </button>
          <button
            v-for="number in pageNumbers"
            :key="number"
            type="button"
            :aria-current="number === page ? 'page' : undefined"
            :disabled="loading"
            @click="page = number"
          >
            {{ number }}
          </button>
          <button
            type="button"
            aria-label="Página siguiente"
            :disabled="page >= pageCount || loading"
            @click="page += 1"
          >
            ›
          </button>
        </nav>
      </footer>
    </template>

    <div v-if="selectedForecast" class="forecast-dialog-backdrop">
      <section
        class="forecast-delete-dialog"
        role="alertdialog"
        aria-modal="true"
        aria-labelledby="forecast-delete-title"
        aria-describedby="forecast-delete-description"
      >
        <h2 id="forecast-delete-title">Eliminar pronóstico</h2>
        <p id="forecast-delete-description">
          ¿Confirmás la eliminación del pronóstico de
          <strong>{{ selectedForecast.city }}</strong> con fecha de publicación
          <strong>{{ formatPublicationDate(selectedForecast.publicationAt) }}</strong>?
          El pronóstico se dará de baja y dejará de aparecer en el portal.
        </p>
        <p v-if="deleteError" class="forecast-list-error" role="alert">{{ deleteError }}</p>
        <div class="forecast-dialog-actions">
          <button class="forecast-action" type="button" :disabled="deleting" @click="selectedForecast = null">
            Cancelar
          </button>
          <button
            class="forecast-action forecast-action-danger"
            type="button"
            :disabled="deleting"
            @click="confirmDelete"
          >
            {{ deleting ? 'Eliminando…' : 'Confirmar' }}
          </button>
        </div>
      </section>
    </div>

    <ForecastDownloadDialog
      v-if="downloadForecastId"
      :id="downloadForecastId"
      :open="downloadDialogOpen"
      @close="closeDownloadDialog"
    />
  </section>
</template>