<script setup>
import { ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { formatNewsDate } from '../newsFixture.js'
import { getNews, useNewsMocks, useNewsRequest } from '../newsApi.js'
import { watchDemoNews } from '../newsDrafts.js'
import NewsHeader from './NewsHeader.vue'
import NewsCover from './NewsCover.vue'
import NewsDemoActions from './NewsDemoActions.vue'
import NewsRichBody from './NewsRichBody.js'

const route = useRoute()
const { data: item, loading, error } = useNewsRequest(
  () => [route.params.id, useNewsMocks ? watchDemoNews() : null],
  ([id], signal) => getNews(id, signal),
)
const imageIndex = ref(0)
watch(item, () => { imageIndex.value = 0 })
</script>

<template>
  <NewsHeader />
  <main class="news-page">
    <p v-if="loading" role="status">Cargando noticia…</p>
    <p v-else-if="error" role="alert">No pudimos cargar la noticia.</p>
    <article v-else-if="item" class="news-detail">
      <NewsCover :src="item.cover" :featured="item.featured" :pinned="item.pinned" />
      <h1>{{ item.title }}</h1>
      <p class="news-meta">Por {{ item.author }} · <time :datetime="item.date">{{ formatNewsDate(item.date) }}</time></p>
      <p v-if="item.updatedAt" class="news-meta">
        Última modificación por {{ item.updatedBy }} ·
        <time :datetime="item.updatedAt">{{ formatNewsDate(item.updatedAt) }}</time>
      </p>
      <NewsDemoActions :item="item" />
      <NewsRichBody v-if="useNewsMocks && item.bodyHtml" :html="item.bodyHtml" />
      <template v-else>
        <p v-for="(paragraph, index) in item.body.split(/\r?\n\s*\r?\n/)" :key="index">{{ paragraph }}</p>
      </template>
      <section v-if="item.gallery.length" class="news-gallery" aria-label="Imágenes de la noticia">
        <ul v-if="item.gallery.length <= 3" class="news-gallery-row">
          <li v-for="(image, index) in item.gallery" :key="index" class="news-gallery-image">
            <img v-if="image.url" :src="image.url" :alt="image.alt" loading="lazy" />
            <span v-else>{{ image }}</span>
          </li>
        </ul>
        <div :class="{ 'news-gallery-compact': item.gallery.length <= 3 }">
          <div class="news-gallery-image news-gallery-stage">
            <img
              v-if="item.gallery[imageIndex].url"
              :src="item.gallery[imageIndex].url"
              :alt="item.gallery[imageIndex].alt"
            />
            <span v-else>{{ item.gallery[imageIndex] }}</span>
            <template v-if="item.gallery.length > 1">
              <button class="news-gallery-arrow news-gallery-prev" type="button" aria-label="Imagen anterior" :disabled="imageIndex === 0" @click="imageIndex--">‹</button>
              <button class="news-gallery-arrow news-gallery-next" type="button" aria-label="Imagen siguiente" :disabled="imageIndex === item.gallery.length - 1" @click="imageIndex++">›</button>
            </template>
          </div>
          <div v-if="item.gallery.length > 1" class="news-gallery-footer">
            <span aria-live="polite">{{ imageIndex + 1 }} / {{ item.gallery.length }}</span>
            <div class="news-gallery-dots" role="group" aria-label="Elegir imagen">
            <button
              v-for="(image, index) in item.gallery"
              :key="index"
              type="button"
              :aria-label="`Mostrar imagen ${index + 1}`"
              :aria-current="index === imageIndex ? 'true' : undefined"
              @click="imageIndex = index"
            />
            </div>
          </div>
        </div>
      </section>
      <p v-if="item.closing"><strong>Observaciones meteorológicas.</strong> {{ item.closing }}</p>
      <RouterLink class="news-back" :to="{ name: 'news', query: { page: route.query.page } }">← Volver a noticias</RouterLink>
    </article>
    <section v-else class="news-unavailable">
      <h1>La noticia no está disponible</h1>
      <p>La noticia que buscás no existe o fue eliminada.</p>
      <RouterLink class="news-back" :to="{ name: 'news', query: { page: route.query.page } }">← Ir al listado de noticias</RouterLink>
    </section>
  </main>
</template>
