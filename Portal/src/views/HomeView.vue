<script setup>
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { summarizeNews } from '../newsFixture.js'
import { getHomeNews, useNewsMocks, useNewsRequest } from '../newsApi.js'
import NewsHeader from './NewsHeader.vue'
import NewsCover from './NewsCover.vue'
import PortalFooter from './PortalFooter.vue'
import ForecastPlate from './ForecastPlate.vue'
import ForecastCityMap from './ForecastCityMap.vue'
import { getHomeForecasts } from '../forecastApi.js'

const sampleContact = {
  email: 'contacto@fcaglp.unlp.edu.ar',
  instagramUrl: 'https://www.instagram.com/grupopronostico.unlp',
  youtubeUrl: 'https://www.youtube.com/@grupopronosticounlp',
}

const {
  data: forecastData, loading: forecastsLoading, error: forecastsError,
} = useNewsRequest(() => true, (_, signal) => getHomeForecasts(signal))
const cities = computed(() => forecastData.value?.cities ?? [])
const chosenCity = ref(null)
// Al entrar se muestra la primera ciudad que ya tenga un pronóstico publicado.
const selectedCity = computed({
  get: () => chosenCity.value
    ?? (cities.value.find(option => forecastData.value.forecasts[option.id]) ?? cities.value[0])?.id,
  set: (id) => { chosenCity.value = id },
})
const city = computed(() => cities.value.find(option => option.id === selectedCity.value))
const forecast = computed(() => forecastData.value?.forecasts[selectedCity.value])

const { data, loading, error } = useNewsRequest(() => true, (_, signal) => getHomeNews(signal))
const route = useRoute()
watch([() => route.hash, loading], ([hash, pending]) => {
  if (hash === '#institucional' && !pending) {
    document.getElementById('institucional')?.scrollIntoView()
  }
}, { flush: 'post' })
const featured = computed(() => data.value?.featured ?? [])
const pinned = computed(() => data.value?.pinned)
const index = ref(0)
const active = computed(() => featured.value[index.value])
const hovered = ref(false)
const focused = ref(false)
let timer

onMounted(() => {
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)')
  timer = window.setInterval(() => {
    if (featured.value.length > 1 && !reducedMotion.matches && !hovered.value && !focused.value) {
      index.value = (index.value + 1) % featured.value.length
    }
  }, 6000)
})

onUnmounted(() => window.clearInterval(timer))
</script>

<template>
  <NewsHeader />
  <main class="news-page">
    <section aria-labelledby="forecasts-title">
      <h1 id="forecasts-title">Pronósticos</h1>
      <p v-if="forecastsLoading" role="status">Cargando pronósticos…</p>
      <p v-else-if="forecastsError" role="alert">No pudimos cargar los pronósticos.</p>
      <div v-else-if="cities.length" class="forecast-layout">
        <div class="forecast-city-card">
          <div class="forecast-city-selector">
            <label for="forecast-city"><span aria-hidden="true">📍</span> Ciudad</label>
            <select id="forecast-city" v-model="selectedCity">
              <option v-for="option in cities" :key="option.id" :value="option.id">{{ option.name }}</option>
            </select>
          </div>
          <ForecastCityMap v-if="city" :city="city" />
        </div>
        <div v-if="forecast && city" class="public-forecast-plates">
          <ForecastPlate :city-name="city.name" :forecast="forecast" :plate="1" />
          <ForecastPlate v-if="forecast.days.length > 2" :city-name="city.name" :forecast="forecast" :plate="2" />
        </div>
        <p v-else-if="city" class="news-intro" role="status">No hay un pronóstico disponible para {{ city.name }}.</p>
      </div>
      <p v-else class="news-intro">Todavía no hay placas de pronóstico disponibles.</p>
    </section>
    <p v-if="loading" role="status">Cargando noticias…</p>
    <p v-else-if="error" role="alert">No pudimos cargar las noticias del inicio.</p>
    <section
      v-if="active"
      class="home-news home-featured"
      aria-labelledby="featured-title"
      @mouseenter="hovered = true"
      @mouseleave="hovered = false"
      @focusin="focused = true"
      @focusout="focused = $event.currentTarget.contains($event.relatedTarget)"
    >
      <header class="home-featured-header">
        <h2 id="featured-title">Noticias destacadas</h2>
        <span>{{ index + 1 }} / {{ featured.length }}</span>
      </header>
      <RouterLink class="home-news-card" :to="{ name: 'news-detail', params: { id: active.id } }">
        <NewsCover :src="active.cover" />
        <div class="news-card-body">
          <h3>{{ active.title }}</h3>
          <p>{{ summarizeNews(active.summary, 70) }}</p>
          <span class="news-back">Leer más</span>
        </div>
      </RouterLink>
      <div v-if="featured.length > 1" class="home-featured-dots" role="group" aria-label="Elegir noticia destacada">
        <button
          v-for="(item, position) in featured"
          :key="item.id"
          type="button"
          :aria-label="`Mostrar noticia ${position + 1}: ${item.title}`"
          :aria-current="index === position ? 'true' : undefined"
          @click="index = position"
        />
      </div>
    </section>
    <section v-if="pinned" class="home-news" aria-label="Noticia fija">
      <RouterLink class="home-news-card home-pinned" :to="{ name: 'news-detail', params: { id: pinned.id } }">
        <NewsCover :src="pinned.cover" :pinned="true" />
        <div class="news-card-body">
          <h2>{{ pinned.title }}</h2>
          <p>{{ summarizeNews(pinned.summary, 70) }}</p>
        </div>
      </RouterLink>
    </section>
  </main>
  <PortalFooter v-bind="useNewsMocks ? sampleContact : {}" />
</template>
