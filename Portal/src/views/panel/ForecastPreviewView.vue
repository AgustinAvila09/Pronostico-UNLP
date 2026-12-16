<script setup>
import { computed, ref } from 'vue'
import { toJpeg } from 'html-to-image'
import { getForecast, toPlate } from '../../forecastApi.js'
import { useNewsRequest } from '../../newsApi.js'
import ForecastPlate from '../ForecastPlate.vue'

const props = defineProps({ id: { type: String, required: true } })

const { data: forecast, loading, error } = useNewsRequest(() => props.id, getForecast)
// "Hoy" es el día de publicación, no el día en que se mira la vista previa.
const plateData = computed(() => forecast.value
  && toPlate(forecast.value, new Date(`${forecast.value.publication_date}T12:00:00-03:00`)))
const publication = computed(() => {
  const [year, month, day] = forecast.value.publication_date.split('-')
  return `${day}/${month}/${year} · ${forecast.value.publication_time} hs`
})

const plates = ref([])
const downloading = ref(false)
const downloadError = ref(false)

function fileName(plate) {
  const city = forecast.value.city.name.normalize('NFD').replace(/[\u0300-\u036f]/g, '')
    .toLowerCase().replace(/[^a-z0-9]+/g, '-')
  return `pronostico-${city}-${forecast.value.publication_date}-placa-${plate}.jpg`
}

async function downloadPlates() {
  downloading.value = true
  downloadError.value = false
  try {
    // Se generan ambas antes de descargar, para no entregar una sola si algo falla.
    const images = []
    for (const element of plates.value) {
      images.push(await toJpeg(element, { pixelRatio: 2, quality: 0.95, style: { margin: '0' } }))
    }
    images.forEach((image, index) => {
      const link = document.createElement('a')
      link.href = image
      link.download = fileName(index + 1)
      link.click()
    })
  } catch {
    downloadError.value = true
  } finally {
    downloading.value = false
  }
}
</script>

<template>
  <main class="news-page">
    <p v-if="loading" role="status">Cargando pronóstico…</p>
    <p v-else-if="error" role="alert">No pudimos cargar el pronóstico.</p>
    <p v-else-if="!forecast">El pronóstico no existe o fue eliminado.</p>
    <template v-else>
      <header class="news-panel-toolbar">
        <div>
          <h1>Previsualizar pronóstico — {{ forecast.city.name }}</h1>
          <p class="news-intro">
            Publicación: {{ publication }} ·
            Estado: {{ forecast.status === 'published' ? 'Publicado' : 'No publicado' }}
          </p>
        </div>
        <button type="button" class="news-outline" :disabled="downloading" @click="downloadPlates">
          {{ downloading ? 'Generando…' : 'Descargar placas JPG' }}
        </button>
      </header>
      <p v-if="downloadError" role="alert">No pudimos generar las placas. Probá de nuevo.</p>
      <div class="forecast-preview-plates">
        <div v-for="plate in 2" :key="plate" ref="plates" class="forecast-export">
          <ForecastPlate :city-name="forecast.city.name" :forecast="plateData" :plate="plate" />
        </div>
      </div>
    </template>
    <RouterLink class="news-back" :to="{ name: 'forecasts' }">Volver</RouterLink>
  </main>
</template>
