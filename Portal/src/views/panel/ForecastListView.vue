<script setup>
import { computed, onMounted, ref } from 'vue'
import { listMockForecasts } from '../../forecasts/forecastListMock'

const forecasts = ref([])
const loading = ref(true)
const error = ref('')
const selectedForecast = ref(null)
const page = ref(1)
const pageSize = 4

const sortedForecasts = computed(() => [...forecasts.value].sort(
  (first, second) => Date.parse(second.publicationAt) - Date.parse(first.publicationAt),
))
const totalPages = computed(() => Math.max(1, Math.ceil(sortedForecasts.value.length / pageSize)))
const visibleForecasts = computed(() => {
  const start = (page.value - 1) * pageSize
  return sortedForecasts.value.slice(start, start + pageSize)
})
const firstVisible = computed(() => sortedForecasts.value.length ? (page.value - 1) * pageSize + 1 : 0)
const lastVisible = computed(() => Math.min(page.value * pageSize, sortedForecasts.value.length))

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
  loading.value = true
  error.value = ''

  try {
    forecasts.value = await listMockForecasts()
  } catch {
    error.value = 'No pudimos cargar los pronósticos. Intentá nuevamente.'
  } finally {
    loading.value = false
  }
}

function removeMockForecast() {
  if (!selectedForecast.value) return

  forecasts.value = forecasts.value.filter(({ id }) => id !== selectedForecast.value.id)
  selectedForecast.value = null
  if (page.value > totalPages.value) page.value = totalPages.value
}

onMounted(loadForecasts)
</script>

<template>
  <section class="forecast-list" aria-labelledby="forecast-list-title">
    <header class="forecast-list-heading">
      <div>
        <h1 id="forecast-list-title">Pronósticos</h1>
        <p>Ordenados por fecha de publicación descendente</p>
      </div>
      <RouterLink class="forecast-new-button" :to="{ name: 'forecast-create' }">
        + Nuevo pronóstico
      </RouterLink>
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

    <template v-else>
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
                    v-if="!forecast.published"
                    class="forecast-action forecast-action-danger"
                    type="button"
                    @click="selectedForecast = forecast"
                  >
                    Eliminar
                  </button>
                  <button
                    class="forecast-action"
                    type="button"
                    disabled
                    title="La descarga se habilitará al integrar la generación de placas."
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
        <span>Mostrando {{ firstVisible }}–{{ lastVisible }} de {{ sortedForecasts.length }} pronósticos</span>
        <nav class="forecast-pagination" aria-label="Paginación de pronósticos">
          <button type="button" aria-current="page" disabled>{{ page }}</button>
          <button type="button" aria-label="Página siguiente" disabled>›</button>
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
          En esta vista de prueba sólo se quitará de la lista actual.
        </p>
        <div class="forecast-dialog-actions">
          <button class="forecast-action" type="button" @click="selectedForecast = null">
            Cancelar
          </button>
          <button class="forecast-action forecast-action-danger" type="button" @click="removeMockForecast">
            Confirmar
          </button>
        </div>
      </section>
    </div>
  </section>
</template>
