<script setup>
import { computed, onMounted, onUnmounted, ref, shallowRef, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getNews, saveNews, useNewsMocks } from '../newsApi.js'
import { newsDrafts } from '../newsDrafts.js'
import { previewImage } from '../newsCrop.js'
import NewsImageCropper from './NewsImageCropper.vue'
import { useSessionStore } from '../stores/session.js'

const route = useRoute()
const router = useRouter()
const session = useSessionStore()
const insidePanel = route.name !== 'news-form-demo'
const simulated = !insidePanel || useNewsMocks
const returnRoute = insidePanel
  ? { name: 'panel-news', query: { page: route.query.page } }
  : { name: 'news' }
const id = route.params.id
const editing = Boolean(id)
const original = shallowRef(null)
const editor = ref(null)
const title = ref('')
const cover = ref(null)
const cropTarget = ref(null)
const gallery = ref([])
const loading = ref(editing || !insidePanel)
const loadError = ref(false)
const busy = ref(false)
const saving = ref(false)
const imageError = ref('')
const coverError = ref('')
const formError = ref('')
const fieldErrors = ref({})
const status = ref('')
const available = computed(() => 5 - gallery.value.length)
const activeFormats = ref([])
const toolGroups = [
  [
    { label: 'Negrita', command: 'bold', icon: 'M6 4h7a4 4 0 0 1 0 8H6z M6 12h8a4 4 0 0 1 0 8H6z' },
    { label: 'Cursiva', command: 'italic', icon: 'M10 4h10M4 20h10M15 4 9 20' },
    { label: 'Subrayado', command: 'underline', icon: 'M6 3v8a6 6 0 0 0 12 0V3M4 21h16' },
  ],
  [
    { label: 'Encabezado', command: 'formatBlock', value: 'h2', icon: 'M3 5v14M13 5v14M3 12h10M16 13a2.5 2.5 0 1 1 5 0c0 2-5 4-5 6h5' },
    { label: 'Cita', command: 'formatBlock', value: 'blockquote', icon: 'M4 6h6v6q0 5-6 6l3-6H4z M14 6h6v6q0 5-6 6l3-6h-3z' },
  ],
  [
    { label: 'Lista con viñetas', command: 'insertUnorderedList', icon: 'M9 5h12M9 12h12M9 19h12M3 5h1M3 12h1M3 19h1' },
    { label: 'Lista numerada', command: 'insertOrderedList', icon: 'M10 6h11M10 12h11M10 18h11M3 5l2-1v5M3 15a2 2 0 1 1 4 0c0 1-4 3-4 5h4' },
  ],
  [
    { label: 'Quitar formato', command: 'removeFormat', icon: 'M2 15 14 3l7 7-10 10H7z M7 10l7 7M11 20h10' },
  ],
]

const detailsRequest = new AbortController()
onUnmounted(() => {
  detailsRequest.abort()
  document.removeEventListener('selectionchange', updateFormats)
})

onMounted(async () => {
  document.addEventListener('selectionchange', updateFormats)
  if (!loading.value) return
  try {
    const item = editing ? await getNews(id, detailsRequest.signal) : newsDrafts.get('new')
    if (detailsRequest.signal.aborted) return
    original.value = item
    title.value = item?.title ?? ''
    cover.value = item?.cover ? { url: item.cover } : null
    gallery.value = (item?.gallery ?? [])
      .map((image, existingIndex) => ({ ...image, existingIndex }))
      .filter(image => image.url)
  } catch (error) {
    if (!detailsRequest.signal.aborted) loadError.value = true
  } finally {
    if (!detailsRequest.signal.aborted) loading.value = false
  }
})

watch(editor, element => {
  if (!element) return
  if (original.value?.bodyHtml) element.innerHTML = original.value.bodyHtml
  else element.textContent = original.value?.body ?? ''
})

function updateFormats() {
  const selection = document.getSelection()
  if (!editor.value?.contains(selection?.anchorNode) || !editor.value.contains(selection.focusNode)) {
    activeFormats.value = []
    return
  }
  const block = document.queryCommandValue('formatBlock').toLowerCase()
  activeFormats.value = toolGroups.flat().filter(tool => {
    if (tool.value) return block === tool.value
    return tool.command !== 'removeFormat' && document.queryCommandState(tool.command)
  }).map(tool => tool.value ?? tool.command)
}

function format({ command, value }) {
  editor.value.focus()
  if (command === 'removeFormat') {
    // El comando nativo solo limpia estilos en línea. También quitamos el formato de bloque.
    const list = activeFormats.value.find(item => item === 'insertOrderedList' || item === 'insertUnorderedList')
    if (list) document.execCommand(list)
    if (activeFormats.value.includes('h2') || activeFormats.value.includes('blockquote')) {
      document.execCommand('formatBlock', false, 'p')
    }
  }
  // Un segundo clic en encabezado o cita devuelve el párrafo a texto normal.
  document.execCommand(command, false, value && activeFormats.value.includes(value) ? 'p' : value)
  updateFormats()
}

function pasteText(event) {
  document.execCommand('insertText', false, event.clipboardData.getData('text/plain'))
}

function applyCrop(changes) {
  Object.assign(cropTarget.value.image, changes)
  cropTarget.value = null
  status.value = ''
}

async function selectImages(event, isCover) {
  const files = Array.from(event.target.files)
  event.target.value = ''
  if (!files.length || busy.value || saving.value) return
  status.value = ''
  const selectionError = isCover ? coverError : imageError
  selectionError.value = ''
  if (!isCover && files.length > available.value) {
    imageError.value = 'La galería admite hasta cinco imágenes.'
    return
  }
  busy.value = true
  try {
    const images = []
    for (const file of files) {
      images.push(await previewImage(file))
    }
    if (isCover) {
      cover.value = images[0]
    } else {
      gallery.value.push(...images)
    }
  } catch (error) {
    selectionError.value = error instanceof DOMException ? 'No se pudo abrir la imagen.' : error.message
  } finally {
    busy.value = false
  }
}

async function save() {
  if (busy.value || saving.value) return
  formError.value = ''
  fieldErrors.value = {}
  status.value = ''
  if (!title.value.trim() || !editor.value.textContent.trim() || !cover.value) {
    formError.value = 'Completá el título, el cuerpo y la portada.'
    return
  }
  if (!simulated) {
    saving.value = true
    try {
      await saveNews({
        id,
        title: title.value.trim(),
        bodyHtml: editor.value.innerHTML,
        coverFile: cover.value.file,
        gallery: gallery.value,
        csrfToken: session.csrfToken,
      })
      await router.push(returnRoute)
    } catch (error) {
      formError.value = error.message
      fieldErrors.value = error.fields ?? {}
    } finally {
      saving.value = false
    }
    return
  }

  const draftId = id ?? (insidePanel ? crypto.randomUUID() : 'new')
  const now = new Date().toISOString()
  const editorName = session.user?.name ?? 'Pronosticador de prueba'
  newsDrafts.set(draftId, {
    ...original.value,
    id: draftId,
    title: title.value.trim(),
    body: editor.value.innerText.trim(),
    bodyHtml: editor.value.innerHTML,
    cover: cover.value.url,
    gallery: gallery.value.map(({ url, alt }) => ({ url, alt })),
    author: original.value?.author ?? editorName,
    date: original.value?.date ?? now,
    updatedAt: editing ? now : null,
    updatedBy: editing ? editorName : null,
  })
  if (insidePanel) {
    router.push(returnRoute)
    return
  }
  status.value = 'Cambios guardados en esta sesión de prueba.'
}
</script>

<template>
  <main class="news-page news-form-page">
    <p><RouterLink class="news-back" :to="returnRoute">{{ insidePanel ? 'Gestión de noticias' : 'Noticias públicas' }}</RouterLink></p>
    <p v-if="loading" role="status">Cargando noticia…</p>
    <p v-else-if="loadError" role="alert">No pudimos cargar la noticia.</p>
    <template v-else-if="!editing || original">
      <h1>{{ editing ? 'Editar noticia' : 'Crear noticia' }}</h1>
      <p class="news-intro">
        {{ simulated
          ? 'Formulario de prueba. Los cambios se guardan en esta sesión.'
          : editing ? 'Los cambios se reflejan en el portal público.' : 'La noticia se publica al guardar.' }}
      </p>
      <form class="news-form" @submit.prevent="save">
        <section class="news-form-card" aria-labelledby="news-content-title">
          <h2 id="news-content-title">Contenido</h2>
          <label for="demo-news-title">Título *</label>
          <input id="demo-news-title" v-model="title" maxlength="200" :disabled="saving" required />
          <span id="demo-news-body">Cuerpo (texto enriquecido) *</span>
          <div class="news-body-field">
            <div class="news-form-toolbar" role="group" aria-label="Formato del texto">
              <div v-for="group in toolGroups" :key="group[0].command" class="news-tool-group">
                <button v-for="tool in group" :key="tool.label" type="button"
                  :aria-label="tool.label" :title="tool.label" :disabled="saving"
                  :aria-pressed="tool.command === 'removeFormat' ? undefined : activeFormats.includes(tool.value ?? tool.command)"
                  @mousedown.prevent @click="format(tool)">
                  <svg viewBox="0 0 24 24" width="19" height="19" fill="none" stroke="currentColor"
                    stroke-linecap="round" stroke-linejoin="round" :stroke-width="tool.command === 'bold' ? 3 : 2" aria-hidden="true">
                    <path :d="tool.icon" />
                  </svg>
                  <span v-if="tool.command === 'removeFormat'">Limpiar formato</span>
                </button>
              </div>
            </div>
            <div ref="editor" class="news-form-editor" :contenteditable="!saving" role="textbox"
              aria-labelledby="demo-news-body" aria-multiline="true" aria-required="true"
              @input="updateFormats" @keyup="updateFormats" @paste.prevent="pasteText" @drop.prevent></div>
          </div>
        </section>

        <section class="news-form-card" aria-labelledby="news-cover-title">
          <h2 id="news-cover-title">Imagen de portada * (800 × 800)</h2>
          <img v-if="cover" class="news-form-preview" :src="cover.url" alt="Vista previa de la portada" />
          <button v-if="cover" type="button" class="news-back news-crop-button" :disabled="busy || saving"
            @click="cropTarget = { image: cover, label: 'portada' }">Recortar portada</button>
          <label for="demo-news-cover">Elegir portada</label>
          <input id="demo-news-cover" type="file" accept="image/jpeg,image/png,image/webp"
            :disabled="busy || saving" @change="selectImages($event, true)" />
          <p class="news-meta">Si no ajustás el encuadre, las imágenes se recortan al centro a 800 × 800 px.</p>
          <p v-if="coverError" role="alert">{{ coverError }}</p>
        </section>

        <section class="news-form-card" aria-labelledby="news-images-title">
          <h2 id="news-images-title">Imágenes opcionales ({{ gallery.length }} de 5)</h2>
          <ul v-if="gallery.length" class="news-form-thumbs">
            <li v-for="(image, index) in gallery" :key="index">
              <img :src="image.url" :alt="image.alt" />
              <button type="button" class="news-back" :disabled="busy || saving" :aria-label="'Recortar imagen ' + (index + 1)"
                @click="cropTarget = { image, label: 'imagen ' + (index + 1) }">Recortar</button>
              <button type="button" class="news-back" :disabled="busy || saving" :aria-label="'Quitar imagen ' + (index + 1)"
                @click="gallery.splice(index, 1)">Quitar</button>
            </li>
          </ul>
          <label for="demo-news-gallery">Agregar imágenes</label>
          <input id="demo-news-gallery" type="file" accept="image/jpeg,image/png,image/webp" multiple
            :disabled="busy || saving || available === 0" @change="selectImages($event, false)" />
          <p v-if="imageError" role="alert">{{ imageError }}</p>
        </section>

        <p v-if="busy" role="status">Procesando imágenes…</p>
        <div v-if="formError" role="alert">
          <p>{{ formError }}</p>
          <ul v-if="Object.keys(fieldErrors).length">
            <li v-for="(message, field) in fieldErrors" :key="field">{{ message }}</li>
          </ul>
        </div>
        <p v-if="saving" role="status">Guardando noticia…</p>
        <p v-if="status" role="status">{{ status }}</p>
        <div class="news-form-actions">
          <RouterLink v-if="!saving" class="news-back" :to="returnRoute">Cancelar</RouterLink>
          <button class="news-back" type="submit" :disabled="busy || saving">
            {{ editing ? 'Guardar' : (simulated ? 'Guardar noticia' : 'Publicar noticia') }}
          </button>
        </div>
      </form>
      <NewsImageCropper v-if="cropTarget" :image="cropTarget.image" :label="cropTarget.label"
        @apply="applyCrop" @cancel="cropTarget = null" />
    </template>
    <h1 v-else>La noticia no está disponible</h1>
  </main>
</template>
