<script setup>
import { computed, onMounted, ref } from 'vue'
import { buenosAiresBoundary } from '../buenosAiresBoundary.js'

const props = defineProps({ city: { type: Object, required: true } })
const canvas = ref(null)
const size = 640
const padding = 44
const points = buenosAiresBoundary.flat()
const west = Math.min(...points.map(([longitude]) => longitude))
const east = Math.max(...points.map(([longitude]) => longitude))
const south = Math.min(...points.map(([, latitude]) => latitude))
const north = Math.max(...points.map(([, latitude]) => latitude))

// La escala horizontal se corrige para la latitud media de la provincia.
const longitudeScale = Math.cos((north + south) / 2 * Math.PI / 180)
const scale = (size - 2 * padding) / Math.max((east - west) * longitudeScale, north - south)
const offsetX = (size - (east - west) * longitudeScale * scale) / 2
const offsetY = (size - (north - south) * scale) / 2

function project(longitude, latitude) {
  return [offsetX + (longitude - west) * longitudeScale * scale, offsetY + (north - latitude) * scale]
}

const marker = computed(() => {
  const [x, y] = project(props.city.longitude, props.city.latitude)
  return { left: `${x / size * 100}%`, top: `${y / size * 100}%` }
})

onMounted(() => {
  const context = canvas.value.getContext('2d')
  if (!context) return
  context.beginPath()
  for (const ring of buenosAiresBoundary) {
    const [first, ...rest] = ring
    context.moveTo(...project(...first))
    for (const point of rest) context.lineTo(...project(...point))
    context.closePath()
  }
  context.fillStyle = '#e9efe2'
  context.fill('evenodd')
  context.strokeStyle = '#58756b'
  context.lineWidth = 2.5
  context.lineJoin = 'round'
  context.stroke()
})
</script>

<template>
  <figure class="forecast-city-map">
    <div class="forecast-map-frame" aria-hidden="true">
      <canvas ref="canvas" :width="size" :height="size"></canvas>
      <span class="forecast-map-marker" :style="marker">📍</span>
    </div>
    <figcaption><strong>{{ city.name }}</strong> · Provincia de Buenos Aires</figcaption>
  </figure>
</template>
