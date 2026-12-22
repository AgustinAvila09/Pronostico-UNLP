<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { watchDemoNews } from '../newsDrafts.js'
import { listNews, useNewsMocks, useNewsRequest } from '../newsApi.js'
import { formatNewsDate } from '../newsFixture.js'
import { useSessionStore } from '../stores/session'
import NewsCover from './NewsCover.vue'
import NewsActions from './NewsActions.vue'

const route = useRoute()
const session = useSessionStore()
const pageSize = 15
const page = computed(() => {
  const requested = Number(route.query.page)
  return Number.isInteger(requested) && requested > 0 && requested <= 2_147_483_647 ? requested : 1
})
const { data, loading, error, reload } = useNewsRequest(
  () => [page.value, useNewsMocks ? watchDemoNews() : null],
  ([page], signal) => listNews({ page, perPage: pageSize }, signal),
)
const total = computed(() => data.value?.total ?? 0)
const lastPage = computed(() => Math.max(1, Math.ceil(total.value / pageSize)))
const pageItems = computed(() => data.value?.items ?? [])
const pageNumbers = computed(() => {
  const start = Math.max(1, Math.min(page.value - 2, lastPage.value - 4))
  const end = Math.min(lastPage.value, start + 4)
  return Array.from({ length: end - start + 1 }, (_, index) => start + index)
})
</script>

<template>
  <main class="news-page">
    <header class="news-panel-toolbar private-page-header">
      <div>
        <h1>Gestión de noticias</h1>
        <p class="news-intro">Orden cronológico inverso</p>
      </div>
      <RouterLink
        v-if="!session.requiresPasswordChange"
        class="news-back"
        :to="{ name: 'panel-news-create' }"
      >
        + Crear noticia
      </RouterLink>
      <span v-else class="news-back private-action-disabled" aria-disabled="true">
        + Crear noticia
      </span>
    </header>
    <p v-if="loading" role="status">Cargando noticias…</p>
    <p v-else-if="error" role="alert">No pudimos cargar las noticias.</p>
    <p v-else-if="page > lastPage">
      No hay noticias en esta página.
      <RouterLink :to="{ name: 'panel-news' }">Ir a la primera página</RouterLink>
    </p>
    <p v-else-if="!pageItems.length">Todavía no hay noticias.</p>
    <ul v-else class="news-grid">
      <li v-for="item in pageItems" :key="item.id" class="news-card">
        <NewsCover :src="item.cover" :featured="item.featured" :pinned="item.pinned" />
        <div class="news-card-body">
          <h2>{{ item.title }}</h2>
          <p>{{ item.summary }}</p>
          <p class="news-meta">Por {{ item.author }} · {{ formatNewsDate(item.date) }}</p>
          <RouterLink class="news-back" :to="{ name: 'panel-news-edit', params: { id: item.id }, query: { page } }">Editar</RouterLink>
          <NewsActions :item="item" allow-delete @changed="reload" />
        </div>
      </li>
    </ul>
    <p v-if="pageItems.length" class="news-meta">
      Mostrando {{ (page - 1) * pageSize + 1 }}–{{ (page - 1) * pageSize + pageItems.length }} de {{ total }} noticias
    </p>
    <nav v-if="lastPage > 1 && page <= lastPage" class="news-pagination" aria-label="Páginas de gestión de noticias">
      <RouterLink v-if="page > 1" :to="{ name: 'panel-news', query: { page: page - 1 } }">Anterior</RouterLink>
      <RouterLink v-for="number in pageNumbers" :key="number"
        :to="{ name: 'panel-news', query: { page: number } }"
        :aria-current="number === page ? 'page' : undefined">{{ number }}</RouterLink>
      <RouterLink v-if="page < lastPage" :to="{ name: 'panel-news', query: { page: page + 1 } }">Siguiente</RouterLink>
    </nav>
  </main>
</template>
