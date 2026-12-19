<script setup>
import { nextTick, onBeforeUnmount, reactive, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'
import { ApiError } from '../../api/http'
import { createCity } from '../../admin/citiesApi'
import { useSessionStore } from '../../stores/session'

const ARGENTINE_PROVINCES = [
  'Buenos Aires',
  'Catamarca',
  'Chaco',
  'Chubut',
  'Córdoba',
  'Corrientes',
  'Entre Ríos',
  'Formosa',
  'Jujuy',
  'La Pampa',
  'La Rioja',
  'Mendoza',
  'Misiones',
  'Neuquén',
  'Río Negro',
  'Salta',
  'San Juan',
  'San Luis',
  'Santa Cruz',
  'Santa Fe',
  'Santiago del Estero',
  'Tierra del Fuego',
  'Tucumán',
]

const router = useRouter()
const session = useSessionStore()
const saving = ref(false)
const mapContainer = ref(null)
const mapError = ref('')
const searchSuggestions = ref([])
const searching = ref(false)
const formError = ref('')
const form = reactive({
  province: '',
  name: '',
  latitude: '',
  longitude: '',
  splits_urban_suburban: false,
})
const fields = reactive({
  province: '',
  name: '',
  latitude: '',
  longitude: '',
})

let map
let marker
let searchTimeout
let searchController

function resetForm() {
  form.province = ''
  form.name = ''
  form.latitude = ''
  form.longitude = ''
  form.splits_urban_suburban = false
  fields.province = ''
  fields.name = ''
  fields.latitude = ''
  fields.longitude = ''
  formError.value = ''
  mapError.value = ''
  searchSuggestions.value = []
}

function getProvinceFromAddress(address = {}) {
  const value = address.state || address.province || address.region || ''
  return ARGENTINE_PROVINCES.find(province =>
    value.toLowerCase().includes(province.toLowerCase()),
  ) || ''
}

function getCityNameFromAddress(address = {}) {
  return address.city
    || address.town
    || address.village
    || address.municipality
    || address.county
    || ''
}

function setCoordinates(latitude, longitude) {
  form.latitude = String(Number(latitude).toFixed(6))
  form.longitude = String(Number(longitude).toFixed(6))
  fields.latitude = ''
  fields.longitude = ''
}

function updateMarker(latitude, longitude) {
  if (!map) return
  const position = [latitude, longitude]
  if (marker) {
    marker.setLatLng(position)
  } else {
    marker = L.marker(position).addTo(map)
  }
  map.setView(position, Math.max(map.getZoom(), 10))
}

async function resolveLocation(latitude, longitude) {
  mapError.value = ''
  setCoordinates(latitude, longitude)
  updateMarker(latitude, longitude)

  try {
    const params = new URLSearchParams({
      format: 'jsonv2',
      lat: String(latitude),
      lon: String(longitude),
      zoom: '10',
      addressdetails: '1',
      'accept-language': 'es',
    })
    const response = await fetch(`https://nominatim.openstreetmap.org/reverse?${params}`)
    if (!response.ok) throw new Error()
    const result = await response.json()
    const address = result.address || {}
    const province = getProvinceFromAddress(address)
    const cityName = getCityNameFromAddress(address)
    if (province) form.province = province
    if (cityName) form.name = cityName
  } catch {
    mapError.value = 'No pudimos resolver la provincia y la ciudad. Podés completarlas manualmente.'
  }
}

function initializeMap() {
  if (!mapContainer.value || map) return
  map = L.map(mapContainer.value, {
    zoomControl: true,
    scrollWheelZoom: true,
  }).setView([-34.6037, -58.3816], 5)

  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '&copy; OpenStreetMap',
    maxZoom: 19,
  }).addTo(map)

  map.on('click', ({ latlng }) => {
    resolveLocation(latlng.lat, latlng.lng)
  })
}

async function searchLocation(event) {
  const query = event.target.value.trim()
  clearTimeout(searchTimeout)
  searchController?.abort()
  searchSuggestions.value = []

  if (query.length < 3) {
    searching.value = false
    return
  }

  searching.value = true
  searchTimeout = window.setTimeout(async () => {
    searchController = new AbortController()
    try {
      const params = new URLSearchParams({
        format: 'jsonv2',
        q: query,
        limit: '5',
        countrycodes: 'ar',
        addressdetails: '1',
        'accept-language': 'es',
      })
      const response = await fetch(
        `https://nominatim.openstreetmap.org/search?${params}`,
        { signal: searchController.signal },
      )
      if (!response.ok) throw new Error()
      searchSuggestions.value = await response.json()
      mapError.value = ''
    } catch (failure) {
      if (failure.name !== 'AbortError') {
        mapError.value = 'No pudimos buscar esa ubicación. Intentá nuevamente.'
      }
    } finally {
      searching.value = false
    }
  }, 350)
}

function selectSuggestion(suggestion) {
  const address = suggestion.address || {}
  const province = getProvinceFromAddress(address)
  const cityName = getCityNameFromAddress(address)
  form.name = cityName || suggestion.display_name.split(',')[0]
  form.province = province
  setCoordinates(suggestion.lat, suggestion.lon)
  updateMarker(Number(suggestion.lat), Number(suggestion.lon))
  searchSuggestions.value = []
  mapError.value = ''
}

function validateForm() {
  fields.province = form.province ? '' : 'Seleccioná una provincia.'
  fields.name = !form.name.trim()
    ? 'El nombre de la ciudad es obligatorio.'
    : form.name.trim().length > 120
      ? 'El nombre admite hasta 120 caracteres.'
      : ''

  const latitude = Number(form.latitude)
  const longitude = Number(form.longitude)
  fields.latitude = form.latitude.trim() && Number.isFinite(latitude) && latitude >= -90 && latitude <= 90
    ? ''
    : 'La latitud debe ser un número entre -90 y 90.'
  fields.longitude = form.longitude.trim() && Number.isFinite(longitude) && longitude >= -180 && longitude <= 180
    ? ''
    : 'La longitud debe ser un número entre -180 y 180.'

  return !fields.province && !fields.name && !fields.latitude && !fields.longitude
}

async function submitCity() {
  if (!validateForm()) return

  saving.value = true
  formError.value = ''
  try {
    await createCity({
      name: form.name.trim(),
      province: form.province,
      latitude: Number(form.latitude),
      longitude: Number(form.longitude),
      splits_urban_suburban: form.splits_urban_suburban,
    }, session.csrfToken)
    await router.push({
      name: 'admin-cities',
      query: { created: `${form.name.trim()} (${form.province})` },
    })
  } catch (failure) {
    if (failure instanceof ApiError) {
      fields.province = failure.fields.province || ''
      fields.name = failure.fields.name || ''
      fields.latitude = failure.fields.latitude || ''
      fields.longitude = failure.fields.longitude || ''
      formError.value = failure.message
      return
    }
    formError.value = 'No pudimos agregar la ciudad. Intentá nuevamente.'
  } finally {
    saving.value = false
  }
}

watch(mapContainer, async (container) => {
  if (container) {
    await nextTick()
    initializeMap()
  }
})

onBeforeUnmount(() => {
  searchController?.abort()
  clearTimeout(searchTimeout)
  map?.remove()
})

nextTick(initializeMap)
</script>

<template>
  <main class="cities-page">
    <div class="admin-top">
      <div>
        <h3>Nueva ciudad</h3>
        <div class="sub">
          Buscá una ubicación o hacé clic en el mapa para completar las coordenadas
        </div>
      </div>
      <RouterLink class="btn btn-ghost" :to="{ name: 'admin-cities' }">
        Volver a ciudades
      </RouterLink>
    </div>

    <section class="cities-form-card" aria-labelledby="city-location-title">
      <h4 id="city-location-title">Ubicación</h4>
      <div class="field cities-search-field">
        <label for="city-search">Buscar localidad</label>
        <input
          id="city-search"
          type="search"
          placeholder="Escribí una ciudad para ubicarla en el mapa…"
          autocomplete="off"
          @input="searchLocation"
        >
        <p v-if="searching" class="hint" role="status">Buscando ubicación…</p>
        <ul v-if="searchSuggestions.length" class="cities-suggestions">
          <li v-for="suggestion in searchSuggestions" :key="suggestion.place_id">
            <button type="button" @click="selectSuggestion(suggestion)">
              {{ suggestion.display_name }}
            </button>
          </li>
        </ul>
      </div>

      <div ref="mapContainer" class="cities-map" aria-label="Mapa para seleccionar la ciudad"></div>
      <p v-if="mapError" class="form-message form-message-error" role="alert">{{ mapError }}</p>
      <p v-else class="hint cities-map-hint">
        Hacé clic en el mapa para resolver la ciudad, la provincia y las coordenadas.
      </p>
    </section>

    <section class="cities-form-card" aria-labelledby="city-data-title">
      <h4 id="city-data-title">Datos resueltos desde el mapa</h4>
      <p v-if="formError" class="form-message form-message-error" role="alert">
        {{ formError }}
      </p>

      <form novalidate @submit.prevent="submitCity">
        <div class="cities-form-grid">
          <div class="field">
            <label for="city-province">Nombre provincia *</label>
            <select
              id="city-province"
              v-model="form.province"
              :aria-invalid="Boolean(fields.province)"
              :aria-describedby="fields.province ? 'city-province-error' : undefined"
              :disabled="saving"
              required
            >
              <option value="" disabled>Seleccioná una provincia</option>
              <option v-for="province in ARGENTINE_PROVINCES" :key="province" :value="province">
                {{ province }}
              </option>
            </select>
            <p v-if="fields.province" id="city-province-error" class="field-error">
              {{ fields.province }}
            </p>
          </div>

          <div class="field">
            <label for="city-name">Nombre ciudad *</label>
            <input
              id="city-name"
              v-model="form.name"
              type="text"
              maxlength="120"
              placeholder="Elegí una ciudad o escribí una nueva"
              :aria-invalid="Boolean(fields.name)"
              :aria-describedby="fields.name ? 'city-name-error' : undefined"
              :disabled="saving"
              required
            >
            <p v-if="fields.name" id="city-name-error" class="field-error">{{ fields.name }}</p>
          </div>

          <div class="field">
            <label for="city-latitude">Latitud * (−90 a 90)</label>
            <input
              id="city-latitude"
              v-model="form.latitude"
              type="number"
              min="-90"
              max="90"
              step="0.000001"
              :aria-invalid="Boolean(fields.latitude)"
              :aria-describedby="fields.latitude ? 'city-latitude-error' : undefined"
              :disabled="saving"
              required
            >
            <p v-if="fields.latitude" id="city-latitude-error" class="field-error">
              {{ fields.latitude }}
            </p>
          </div>

          <div class="field">
            <label for="city-longitude">Longitud * (−180 a 180)</label>
            <input
              id="city-longitude"
              v-model="form.longitude"
              type="number"
              min="-180"
              max="180"
              step="0.000001"
              :aria-invalid="Boolean(fields.longitude)"
              :aria-describedby="fields.longitude ? 'city-longitude-error' : undefined"
              :disabled="saving"
              required
            >
            <p v-if="fields.longitude" id="city-longitude-error" class="field-error">
              {{ fields.longitude }}
            </p>
          </div>
        </div>

        <div class="field cities-split-field">
          <label>División de temperatura</label>
          <label class="cities-checkbox">
            <input
              v-model="form.splits_urban_suburban"
              type="checkbox"
              :disabled="saving"
            >
            Divide en zona urbana y suburbana
          </label>
          <p class="hint">Se define al crear la ciudad y no puede modificarse luego.</p>
        </div>

        <div class="cities-form-actions">
          <RouterLink class="btn btn-ghost" :to="{ name: 'admin-cities' }">
            Cancelar
          </RouterLink>
          <button class="btn btn-navy" type="submit" :disabled="saving">
            {{ saving ? 'Guardando…' : 'Guardar ciudad' }}
          </button>
        </div>
      </form>
    </section>
  </main>
</template>
