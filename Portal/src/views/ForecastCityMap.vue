<script setup>
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'
import iconUrl from 'leaflet/dist/images/marker-icon.png'
import iconRetinaUrl from 'leaflet/dist/images/marker-icon-2x.png'
import shadowUrl from 'leaflet/dist/images/marker-shadow.png'
import { buenosAiresBoundary } from '../buenosAiresBoundary.js'

const props = defineProps({ cities: { type: Array, required: true } })
const selectedCity = defineModel({ type: Number, required: true })
const container = ref(null)
const offline = ref(false)
const markers = new Map()
const icon = L.icon({
  iconUrl, iconRetinaUrl, shadowUrl, iconSize: [25, 41], iconAnchor: [12, 41],
  shadowSize: [41, 41], tooltipAnchor: [0, -34],
})
let map
let resizeObserver
let overview = true

function showAll() {
  overview = true
  map.stop()
  const bounds = L.latLngBounds([...markers.values()].map(marker => marker.getLatLng()))
  if (bounds.isValid()) {
    map.fitBounds(bounds, { paddingTopLeft: [25, 55], paddingBottomRight: [25, 32], maxZoom: 10, animate: false })
  } else {
    map.setView([-36.5, -60], 6)
  }
}

function focusCity(id, withTransition = true) {
  const marker = markers.get(id)
  if (!marker) return showAll()
  overview = false
  const animate = withTransition && !window.matchMedia('(prefers-reduced-motion: reduce)').matches
  map.flyTo(marker.getLatLng(), 10, { animate, duration: 1.15 })
}

function drawCities() {
  for (const marker of markers.values()) marker.remove()
  markers.clear()
  for (const city of props.cities) {
    if (!Number.isFinite(city.latitude) || !Number.isFinite(city.longitude)) continue
    const label = document.createElement('strong')
    label.textContent = city.name
    const marker = L.marker([city.latitude, city.longitude], {
      icon, title: city.name, alt: city.name,
    }).addTo(map).bindTooltip(label, { direction: 'top' })
    marker.on('click', () => {
      if (selectedCity.value === city.id) focusCity(city.id)
      else selectedCity.value = city.id
    })
    markers.set(city.id, marker)
  }
  focusCity(selectedCity.value, false)
}

onMounted(() => {
  map = L.map(container.value, { scrollWheelZoom: false, zoomSnap: 0.5 })
  const tiles = L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
    maxZoom: 19,
  }).addTo(map)

  // El contorno local mantiene los marcadores utilizables si falla la cartografía.
  const boundary = L.polygon(buenosAiresBoundary.map(ring => ring.map(([lng, lat]) => [lat, lng])), {
    color: '#58756b', weight: 1, fillColor: '#e9efe2', fillOpacity: 1, interactive: false,
  })
  // Una tesela fallida no debe tapar las que sí llegaron.
  tiles.on('load', () => {
    offline.value = !tiles.getContainer().querySelector('.leaflet-tile-loaded')
    if (offline.value) boundary.addTo(map)
    else boundary.remove()
  })
  drawCities()
  resizeObserver = new ResizeObserver(() => {
    map.invalidateSize()
    if (overview) showAll()
  })
  resizeObserver.observe(container.value)
})

watch(() => props.cities, drawCities)
watch(selectedCity, id => focusCity(id))
onBeforeUnmount(() => {
  resizeObserver?.disconnect()
  map?.remove()
})
</script>

<template>
  <div class="forecast-map-frame">
    <div ref="container" class="forecast-city-map" role="region" aria-label="Mapa de ciudades con pronóstico"></div>
    <button class="forecast-map-reset" type="button" title="Ver todas las ciudades"
      aria-label="Ver todas las ciudades" @click="showAll">
      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
        <path d="M4 10V4h6m4 0h6v6m0 4v6h-6m-4 0H4v-6" />
      </svg>
    </button>
    <span v-if="offline" class="forecast-map-offline" role="status">Mapa sin conexión</span>
  </div>
</template>
