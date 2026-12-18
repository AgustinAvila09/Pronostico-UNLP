<script setup>
import { computed, onBeforeUnmount, ref, watch } from 'vue'
import { toJpeg } from 'html-to-image'
import { getForecast, toPlate } from '../../forecastApi.js'
import ForecastPlate from '../ForecastPlate.vue'

const props = defineProps({
  id: { type: String, required: true },
  open: { type: Boolean, default: false },
  forecast: { type: Object, default: null },
})
const emit = defineEmits(['close'])

const detail = ref(null)
const loading = ref(false)
const error = ref('')
const downloading = ref(false)
const downloadError = ref('')
const plates = ref([])
let requestController

const plateData = computed(() => detail.value
  && toPlate(detail.value, new Date(`${detail.value.publication_date}T12:00:00-03:00`)))
const publicationDate = computed(() => {
  if (!detail.value) return ''
  const [year, month, day] = detail.value.publication_date.split('-')
  return `${day}/${month}/${year}`
})

function fileName(plate) {
  const city = detail.value.city.name.normalize('NFD').replace(/[\u0300-\u036f]/g, '')
    .toLowerCase().replace(/[^a-z0-9]+/g, '-')
  return `pronostico-${city}-${detail.value.publication_date}-placa-${plate}.jpg`
}

function closeDialog() {
  if (downloading.value) return
  emit('close')
}

async function loadForecast() {
  requestController?.abort()
  requestController = new AbortController()
  const { signal } = requestController
  loading.value = true
  error.value = ''
  detail.value = props.forecast

  if (props.forecast) {
    loading.value = false
    return
  }

  try {
    detail.value = await getForecast(props.id, signal)
    if (signal.aborted) return
    if (!detail.value) error.value = 'El pronóstico no existe o fue eliminado.'
  } catch (failure) {
    if (!signal.aborted) {
      error.value = failure.message || 'No pudimos cargar el pronóstico.'
    }
  } finally {
    if (!signal.aborted) loading.value = false
  }
}

async function downloadPlates() {
  if (!detail.value || downloading.value) return

  downloading.value = true
  downloadError.value = ''
  try {
    const images = []
    for (const element of plates.value) {
      images.push(await toJpeg(element, {
        pixelRatio: 2,
        quality: 0.95,
        style: { margin: '0' },
      }))
    }
    images.forEach((image, index) => {
      const link = document.createElement('a')
      link.href = image
      link.download = fileName(index + 1)
      link.click()
    })
    emit('close')
  } catch {
    downloadError.value = 'No pudimos generar las placas. Probá de nuevo.'
  } finally {
    downloading.value = false
  }
}

watch(
  () => [props.open, props.id, props.forecast],
  ([open]) => {
    if (!open) {
      requestController?.abort()
      detail.value = null
      error.value = ''
      downloadError.value = ''
      return
    }
    loadForecast()
  },
  { immediate: true },
)

onBeforeUnmount(() => requestController?.abort())
</script>

<template>
  <div v-if="open" class="forecast-dialog-backdrop">
    <section
      class="forecast-download-dialog"
      role="alertdialog"
      aria-modal="true"
      aria-labelledby="forecast-download-title"
      aria-describedby="forecast-download-description"
    >
      <h2 id="forecast-download-title">Descargar placas JPG</h2>

      <p v-if="loading" role="status">Cargando pronóstico…</p>
      <p v-else-if="error" class="forecast-list-error" role="alert">{{ error }}</p>
      <template v-else-if="detail">
        <p id="forecast-download-description">
          ¿Querés descargar las placas JPG del pronóstico de
          <strong>{{ detail.city.name }}</strong> con fecha de publicación
          <strong>{{ publicationDate }}</strong>?
        </p>
        <p v-if="downloadError" class="forecast-list-error" role="alert">{{ downloadError }}</p>
        <div class="forecast-download-source" aria-hidden="true">
          <div v-for="plate in 2" :key="plate" ref="plates" class="forecast-export">
            <ForecastPlate
              :city-name="detail.city.name"
              :forecast="plateData"
              :plate="plate"
            />
          </div>
        </div>
      </template>

      <div class="forecast-dialog-actions">
        <button
          class="forecast-action"
          type="button"
          :disabled="downloading"
          @click="closeDialog"
        >
          Cancelar
        </button>
        <button
          v-if="detail && !error"
          class="forecast-action"
          type="button"
          :disabled="downloading"
          @click="downloadPlates"
        >
          {{ downloading ? 'Generando…' : 'Sí, descargar' }}
        </button>
      </div>
    </section>
  </div>
</template>
