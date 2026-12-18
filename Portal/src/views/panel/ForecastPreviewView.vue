<script setup>
import { computed, ref } from 'vue'
import { getForecast, toPlate } from '../../forecastApi.js'
import { useNewsRequest } from '../../newsApi.js'
import ForecastPlate from '../ForecastPlate.vue'
import ForecastDownloadDialog from './ForecastDownloadDialog.vue'

const props = defineProps({ id: { type: String, required: true } })

const { data: forecast, loading, error } = useNewsRequest(() => props.id, getForecast)
// "Hoy" es el día de publicación, no el día en que se mira la vista previa.
const plateData = computed(() => forecast.value
  && toPlate(forecast.value, new Date(`${forecast.value.publication_date}T12:00:00-03:00`)))
const publication = computed(() => {
  const [year, month, day] = forecast.value.publication_date.split('-')
  return `${day}/${month}/${year} · ${forecast.value.publication_time} hs`
})

const downloadDialogOpen = ref(false)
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
        <button type="button" class="news-outline" @click="downloadDialogOpen = true">
          Descargar placas JPG
        </button>
      </header>
      <div class="forecast-preview-plates">
        <div v-for="plate in 2" :key="plate" class="forecast-export">
          <ForecastPlate :city-name="forecast.city.name" :forecast="plateData" :plate="plate" />
        </div>
      </div>
      <ForecastDownloadDialog
        :id="props.id"
        :forecast="forecast"
        :open="downloadDialogOpen"
        @close="downloadDialogOpen = false"
      />
    </template>
    <RouterLink class="news-back" :to="{ name: 'forecasts' }">Volver</RouterLink>
  </main>
</template>
