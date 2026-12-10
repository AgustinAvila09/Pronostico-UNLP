<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { getDemoNews } from '../newsDrafts.js'
import { formatNewsDate, summarizeNews } from '../newsFixture.js'
import NewsCover from './NewsCover.vue'
import NewsDemoActions from './NewsDemoActions.vue'

const items = computed(getDemoNews)
const route = useRoute()
const pageSize = 15
const lastPage = computed(() => Math.max(1, Math.ceil(items.value.length / pageSize)))
const page = computed(() => {
  const requested = Number(route.query.page)
  return Number.isInteger(requested) && requested > 0 ? Math.min(requested, lastPage.value) : 1
})
const pageItems = computed(() => items.value.slice((page.value - 1) * pageSize, page.value * pageSize))
</script>

<template>
  <main class="news-page">
    <header class="news-panel-toolbar">
      <div>
        <h1>Gestión de noticias</h1>
        <p class="news-intro">Orden cronológico inverso · Datos de prueba</p>
      </div>
      <RouterLink class="news-back" :to="{ name: 'panel-news-create' }">+ Crear noticia</RouterLink>
    </header>
    <ul class="news-grid">
      <li v-for="item in pageItems" :key="item.id" class="news-card">
        <NewsCover :src="item.cover" :featured="item.featured" :pinned="item.pinned" />
        <div class="news-card-body">
          <h2>{{ item.title }}</h2>
          <p>{{ summarizeNews(item.body, 150) }}</p>
          <p class="news-meta">Por {{ item.author }} · {{ formatNewsDate(item.date) }}</p>
          <RouterLink class="news-outline" :to="{ name: 'panel-news-edit', params: { id: item.id }, query: { page } }">Editar</RouterLink>
          <NewsDemoActions :item="item" />
        </div>
      </li>
    </ul>
    <p v-if="items.length" class="news-meta">
      Mostrando {{ (page - 1) * pageSize + 1 }}–{{ (page - 1) * pageSize + pageItems.length }} de {{ items.length }} noticias
    </p>
    <nav v-if="lastPage > 1" class="news-pagination" aria-label="Páginas de gestión de noticias">
      <RouterLink v-if="page > 1" :to="{ name: 'panel-news', query: { page: page - 1 } }">Anterior</RouterLink>
      <RouterLink v-for="number in lastPage" :key="number"
        :to="{ name: 'panel-news', query: { page: number } }"
        :aria-current="number === page ? 'page' : undefined">{{ number }}</RouterLink>
      <RouterLink v-if="page < lastPage" :to="{ name: 'panel-news', query: { page: page + 1 } }">Siguiente</RouterLink>
    </nav>
  </main>
</template>
