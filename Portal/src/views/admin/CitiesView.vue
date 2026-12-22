<script setup>
import { computed, onBeforeUnmount, ref } from 'vue'
import { useRoute } from 'vue-router'
import { deleteCity, listCities } from '../../admin/citiesApi'
import { useSessionStore } from '../../stores/session'

const session = useSessionStore()
const route = useRoute()
const cities = ref([])
const page = ref(1)
const pageSize = 10
const loading = ref(true)
const error = ref('')
const deleting = ref(false)
const selectedCity = ref(null)
const deleteError = ref('')
const successMessage = ref(
  route.query.created
    ? `La ciudad ${route.query.created} se agregó correctamente.`
    : '',
)

let requestController

const pageCount = computed(() => Math.max(1, Math.ceil(cities.value.length / pageSize)))
const firstVisible = computed(() =>
  cities.value.length ? (page.value - 1) * pageSize + 1 : 0,
)
const lastVisible = computed(() =>
  Math.min(page.value * pageSize, cities.value.length),
)
const pageNumbers = computed(() => {
  const start = Math.max(1, Math.min(page.value - 2, pageCount.value - 4))
  const end = Math.min(pageCount.value, start + 4)
  return Array.from({ length: end - start + 1 }, (_, index) => start + index)
})
const visibleCities = computed(() =>
  cities.value.slice((page.value - 1) * pageSize, page.value * pageSize),
)

async function loadCities() {
  requestController?.abort()
  requestController = new AbortController()
  const { signal } = requestController
  loading.value = true
  error.value = ''

  try {
    const result = await listCities(signal)
    if (!signal.aborted) {
      cities.value = [...result.items]
        .sort((first, second) =>
          first.province.localeCompare(second.province, 'es')
          || first.name.localeCompare(second.name, 'es'),
        )
      if (page.value > pageCount.value) page.value = pageCount.value
    }
  } catch (failure) {
    if (!signal.aborted) error.value = failure.message || 'No pudimos cargar las ciudades.'
  } finally {
    if (!signal.aborted) loading.value = false
  }
}

async function confirmDelete() {
  if (!selectedCity.value || deleting.value) return

  deleting.value = true
  deleteError.value = ''
  try {
    await deleteCity(selectedCity.value.id, session.csrfToken)
    successMessage.value =
      `${selectedCity.value.name} (${selectedCity.value.province}) se eliminó correctamente.`
    selectedCity.value = null
    await loadCities()
  } catch (failure) {
    deleteError.value = failure.message || 'No pudimos eliminar la ciudad.'
  } finally {
    deleting.value = false
  }
}

onBeforeUnmount(() => requestController?.abort())
loadCities()
</script>

<template>
  <main class="cities-page">
    <header class="admin-top private-page-header">
      <div>
        <h3>Ciudades</h3>
        <div class="sub">Cobertura actual del sistema meteorológico</div>
      </div>
      <RouterLink
        v-if="!session.requiresPasswordChange"
        class="btn btn-navy"
        :to="{ name: 'admin-city-create' }"
      >
        + Nueva ciudad
      </RouterLink>
      <span v-else class="btn btn-navy private-action-disabled" aria-disabled="true">
        + Nueva ciudad
      </span>
    </header>

    <p v-if="successMessage" class="form-message form-message-success" role="status">
      {{ successMessage }}
    </p>

    <section class="cities-list-section" aria-label="Ciudades habilitadas">
      <p v-if="loading" class="cities-state" role="status">Cargando ciudades…</p>
      <div v-else-if="error" class="cities-state cities-error" role="alert">
        <p>{{ error }}</p>
        <button class="btn btn-outline" type="button" @click="loadCities">Reintentar</button>
      </div>
      <p v-else-if="!cities.length" class="cities-state" role="status">
        Todavía no hay ciudades habilitadas.
      </p>
      <div v-else class="cities-table-wrap">
        <table class="cities-table">
          <thead>
            <tr>
              <th>Ciudad</th>
              <th>Provincia</th>
              <th>Coordenadas</th>
              <th>Temperatura</th>
              <th>Acciones</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="city in visibleCities" :key="city.id">
              <td data-label="Ciudad">{{ city.name }}</td>
              <td data-label="Provincia">{{ city.province }}</td>
              <td data-label="Coordenadas">
                {{ city.latitude.toFixed(4) }}, {{ city.longitude.toFixed(4) }}
              </td>
              <td data-label="Temperatura">
                {{ city.splits_urban_suburban ? 'Urbana y suburbana' : 'Una única zona' }}
              </td>
              <td data-label="Acciones">
                <button
                  class="btn btn-red btn-sm"
                  type="button"
                  @click="selectedCity = city"
                >
                  Eliminar
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <footer v-if="cities.length" class="cities-footer">
        <span>
          Mostrando {{ firstVisible }}–{{ lastVisible }} de {{ cities.length }} ciudades
        </span>
        <nav class="cities-pagination" aria-label="Paginación de ciudades">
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
    </section>

    <div v-if="selectedCity" class="cities-dialog-backdrop">
      <section
        class="cities-dialog"
        role="alertdialog"
        aria-modal="true"
        aria-labelledby="delete-city-title"
        aria-describedby="delete-city-description"
      >
        <h2 id="delete-city-title">🗑️ Eliminar ciudad</h2>
        <p id="delete-city-description">
          ¿Confirma la acción?<br><br>
          Se dará de baja <strong>{{ selectedCity.name }} ({{ selectedCity.province }})</strong>.
          Dejará de aparecer al cargar nuevos pronósticos. Los pronósticos ya publicados se
          mantienen visibles en el portal.
        </p>
        <p v-if="deleteError" class="form-message form-message-error" role="alert">
          {{ deleteError }}
        </p>
        <div class="cities-dialog-actions">
          <button
            class="btn btn-ghost"
            type="button"
            :disabled="deleting"
            @click="selectedCity = null"
          >
            Cancelar
          </button>
          <button
            class="btn btn-red"
            type="button"
            :disabled="deleting"
            @click="confirmDelete"
          >
            {{ deleting ? 'Eliminando…' : 'Confirmar' }}
          </button>
        </div>
      </section>
    </div>
  </main>
</template>
