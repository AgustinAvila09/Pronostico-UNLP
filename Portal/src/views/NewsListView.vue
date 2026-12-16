<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { formatNewsDate } from '../newsFixture.js'
import { listNews, useNewsMocks, useNewsRequest } from '../newsApi.js'
import { watchDemoNews } from '../newsDrafts.js'
import NewsHeader from './NewsHeader.vue'
import NewsCover from './NewsCover.vue'
import NewsActions from './NewsActions.vue'

const route = useRoute()
const page = computed(() => {
  const requested = Number(route.query.page)
  return Number.isInteger(requested) && requested >= 1 && requested <= 2_147_483_647
    ? requested
    : 1
})
const { data, loading, error, reload } = useNewsRequest(
  () => [page.value, useNewsMocks ? watchDemoNews() : null],
  ([page], signal) => listNews({ page }, signal),
)
const lastPage = computed(() => Math.max(1, Math.ceil((data.value?.total ?? 0) / 15)))
const pageNumbers = computed(() => {
  const center = Math.min(page.value, lastPage.value)
  const start = Math.max(1, Math.min(center - 2, lastPage.value - 4))
  const end = Math.min(lastPage.value, start + 4)
  return Array.from({ length: end - start + 1 }, (_, index) => start + index)
})
</script>

<template>
  <NewsHeader />
  <main class="news-page">
    <h1>Noticias</h1>
    <p class="news-intro">Novedades institucionales del Grupo de Pronóstico<span v-if="useNewsMocks"> · Datos de prueba</span></p>
    <p v-if="loading" role="status">Cargando noticias…</p>
    <p v-else-if="error" role="alert">No pudimos cargar las noticias.</p>
    <p v-else-if="page > lastPage">
      No hay noticias en esta página.
      <RouterLink :to="{ name: 'news' }">Ir a la primera página</RouterLink>
    </p>
    <p v-else-if="!data?.items.length">Todavía no hay noticias.</p>
    <ul v-else class="news-grid">
      <li v-for="item in data.items" :key="item.id" class="news-card">
        <NewsCover :src="item.cover" :featured="item.featured" :pinned="item.pinned" />
        <div class="news-card-body">
          <h2>
            <RouterLink :to="{ name: 'news-detail', params: { id: item.id }, query: { page } }">
              {{ item.title }}
            </RouterLink>
          </h2>
          <p>{{ item.summary }}</p>
          <p class="news-meta">
            Por {{ item.author }}<br />
            <time :datetime="item.date">{{ formatNewsDate(item.date) }}</time>
          </p>
          <NewsActions :item="item" @changed="reload" />
        </div>
      </li>
    </ul>
    <nav v-if="lastPage > 1 && page <= lastPage" class="news-pagination" aria-label="Páginas de noticias">
      <RouterLink v-if="page > 1" :to="{ name: 'news', query: { page: page - 1 } }">Anterior</RouterLink>
      <RouterLink
        v-for="number in pageNumbers"
        :key="number"
        :to="{ name: 'news', query: { page: number } }"
        :aria-current="number === page ? 'page' : undefined"
        :aria-label="`Página ${number}`"
      >{{ number }}</RouterLink>
      <RouterLink v-if="page < lastPage" :to="{ name: 'news', query: { page: page + 1 } }">Siguiente</RouterLink>
    </nav>
  </main>
</template>
