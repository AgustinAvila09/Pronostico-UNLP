<script setup>
import { computed, ref } from 'vue'
import { toJpeg } from 'html-to-image'
import { getForecast, toPlate } from '../../forecastApi.js'
import { useNewsRequest } from '../../newsApi.js'
import ForecastCanvaPlate from './ForecastCanvaPlate.vue'

const props = defineProps({ id: { type: String, required: true } })
const { data: forecast, loading, error } = useNewsRequest(() => props.id, getForecast)
const selectedPlate = ref(1)
const downloading = ref(false)
const downloadError = ref('')
const plateElements = ref([])

const plateData = computed(() => forecast.value
  && toPlate(forecast.value, new Date(`${forecast.value.publication_date}T12:00:00-03:00`)))
const publicationDate = computed(() => {
  if (!forecast.value) return ''
  const [year, month, day] = forecast.value.publication_date.split('-')
  const months = ['ENE', 'FEB', 'MAR', 'ABR', 'MAY', 'JUN', 'JUL', 'AGO', 'SEP', 'OCT', 'NOV', 'DIC']
  return `${day}/${months[Number(month) - 1]}/${year.slice(-2)}`
})

function fileName(plate) {
  const city = forecast.value.city.name.normalize('NFD').replace(/[\u0300-\u036f]/g, '')
    .toLowerCase().replace(/[^a-z0-9]+/g, '-')
  return `pronostico-${city}-${forecast.value.publication_date}-placa-${plate}.jpg`
}

async function downloadPlates() {
  if (!forecast.value || downloading.value) return

  downloading.value = true
  downloadError.value = ''
  try {
    const images = []
    for (const element of plateElements.value) {
      images.push(await toJpeg(element, {
        width: 1080,
        height: 1350,
        pixelRatio: 1,
        quality: 0.95,
        style: { margin: '0' },
      }))
    }
    images.forEach((image, index) => {
      const link = document.createElement('a')
      link.href = image
      link.download = fileName(index + 1)
      document.body.appendChild(link)
      link.click()
      link.remove()
    })
  } catch {
    downloadError.value = 'No pudimos generar las placas. Probá de nuevo.'
  } finally {
    downloading.value = false
  }
}
</script>

<template>
  <main class="news-page forecast-download-preview">
    <p v-if="loading" role="status">Cargando pronóstico…</p>
    <p v-else-if="error" role="alert">No pudimos cargar el pronóstico.</p>
    <p v-else-if="!forecast">El pronóstico no existe o fue eliminado.</p>
    <template v-else>
      <header class="news-panel-toolbar">
        <div>
          <h1>Previsualizar descarga — {{ forecast.city.name }}</h1>
          <p class="news-intro">
            Previsualización de las placas para Instagram (1080 × 1350 px). Seleccioná la placa que querés revisar antes de descargar ambas imágenes.
          </p>
        </div>
        <div class="forecast-download-actions">
          <button
            class="news-outline"
            type="button"
            :disabled="downloading"
            @click="downloadPlates"
          >
            {{ downloading ? 'Generando…' : 'Descargar ambas placas JPG' }}
          </button>
        </div>
      </header>

      <p v-if="downloadError" class="forecast-list-error" role="alert">{{ downloadError }}</p>

      <nav class="forecast-download-selector" aria-label="Seleccionar placa">
        <button
          v-for="plate in 2"
          :key="plate"
          type="button"
          :aria-pressed="selectedPlate === plate"
          @click="selectedPlate = plate"
        >
          Placa {{ plate }}
        </button>
      </nav>

      <div class="forecast-download-stage">
        <ForecastCanvaPlate
          :city-name="forecast.city.name"
          :forecast="plateData"
          :publication-date="publicationDate"
          :plate="selectedPlate"
        />
      </div>

      <div class="forecast-download-source" aria-hidden="true">
        <div v-for="plate in 2" :key="plate" ref="plateElements" class="forecast-export">
          <ForecastCanvaPlate
            :city-name="forecast.city.name"
            :forecast="plateData"
            :publication-date="publicationDate"
            :plate="plate"
          />
        </div>
      </div>
    </template>

    <RouterLink class="news-back" :to="{ name: 'forecasts' }">Volver</RouterLink>
  </main>
</template>

<style scoped>
.forecast-download-preview {
  max-width: 70rem;
}

.forecast-download-actions {
  display: flex;
  gap: 10px;
}

.forecast-download-selector {
  display: flex;
  justify-content: center;
  gap: 8px;
  margin: 18px 0 12px;
}

.forecast-download-selector button {
  padding: 8px 14px;
  border: 1px solid #9bb2c6;
  border-radius: 8px;
  color: #153b5b;
  background: white;
  font: inherit;
  font-weight: 700;
  cursor: pointer;
}

.forecast-download-selector button[aria-pressed="true"] {
  color: white;
  background: #153b5b;
}

.forecast-download-stage {
  display: flex;
  justify-content: center;
  overflow: auto;
  padding: 18px;
  border-radius: 12px;
  background: #dce6ed;
}

.forecast-download-stage > :deep(.ig-plate) {
  zoom: 0.56;
  flex-shrink: 0;
  box-shadow: 0 10px 28px rgb(21 59 91 / 16%);
}

.forecast-download-source .forecast-export {
  width: 1080px;
  height: 1350px;
}

.forecast-download-preview .forecast-list-error {
  margin: 12px 0;
  padding: 10px 12px;
  border-radius: 8px;
}

@media (max-width: 52rem) {
  .forecast-download-stage > :deep(.ig-plate) {
    zoom: 0.34;
  }
}
</style>
