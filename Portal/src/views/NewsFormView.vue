<script setup>
import { computed, onMounted, onUnmounted, ref, shallowRef, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getNews, saveNews, useNewsMocks } from '../newsApi.js'
import { newsDrafts } from '../newsDrafts.js'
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
const cover = ref('')
const coverFile = shallowRef(null)
const gallery = ref([])
const loading = ref(editing || !insidePanel)
const loadError = ref(false)
const busy = ref(false)
const saving = ref(false)
const imageError = ref('')
const formError = ref('')
const fieldErrors = ref({})
const status = ref('')
const available = computed(() => 5 - gallery.value.length)
const tools = [
  { label: 'Negrita', text: 'B', command: 'bold' },
  { label: 'Cursiva', text: 'I', command: 'italic' },
  { label: 'Subrayado', text: 'U', command: 'underline' },
  { label: 'Encabezado', text: 'H2', command: 'formatBlock', value: 'h2' },
  { label: 'Lista con viñetas', text: '• Lista', command: 'insertUnorderedList' },
  { label: 'Lista numerada', text: '1. Lista', command: 'insertOrderedList' },
  { label: 'Cita', text: '❝', command: 'formatBlock', value: 'blockquote' },
  { label: 'Quitar formato', text: 'Limpiar', command: 'removeFormat' },
]

const detailsRequest = new AbortController()
onUnmounted(() => detailsRequest.abort())

onMounted(async () => {
  if (!loading.value) return
  try {
    const item = editing ? await getNews(id, detailsRequest.signal) : newsDrafts.get('new')
    if (detailsRequest.signal.aborted) return
    original.value = item
    title.value = item?.title ?? ''
    cover.value = item?.cover ?? ''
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

function format({ command, value }) {
  editor.value.focus()
  document.execCommand(command, false, value)
}

function pasteText(event) {
  document.execCommand('insertText', false, event.clipboardData.getData('text/plain'))
}

async function squareImage(file) {
  if (!['image/jpeg', 'image/png', 'image/webp'].includes(file.type)) {
    throw new Error('Elegí una imagen JPG, PNG o WebP.')
  }
  const bitmap = await createImageBitmap(file)
  try {
    const size = Math.min(bitmap.width, bitmap.height)
    const canvas = document.createElement('canvas')
    canvas.width = canvas.height = 800
    canvas.getContext('2d').drawImage(
      bitmap, (bitmap.width - size) / 2, (bitmap.height - size) / 2, size, size, 0, 0, 800, 800,
    )
    return canvas.toDataURL('image/jpeg', 0.9)
  } finally {
    bitmap.close()
  }
}

async function selectImages(event, isCover) {
  const files = Array.from(event.target.files)
  event.target.value = ''
  if (!files.length || busy.value || saving.value) return
  status.value = ''
  imageError.value = ''
  if (!isCover && files.length > available.value) {
    imageError.value = 'La galería admite hasta cinco imágenes.'
    return
  }
  busy.value = true
  try {
    const images = []
    for (const file of files) {
      images.push({ url: await squareImage(file), alt: file.name, ...(simulated ? {} : { file }) })
    }
    if (isCover) {
      cover.value = images[0].url
      coverFile.value = images[0].file ?? null
    } else {
      gallery.value.push(...images)
    }
  } catch (error) {
    imageError.value = error instanceof Error ? error.message : 'No se pudo abrir la imagen.'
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
        coverFile: coverFile.value,
        gallery: gallery.value,
        csrfToken: session.user?.csrf_token,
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
    cover: cover.value,
    gallery: [...gallery.value],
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
    <p><RouterLink class="news-back" :to="returnRoute">{{ insidePanel ? '← Gestión de noticias' : '← Noticias públicas' }}</RouterLink></p>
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
          <div class="news-form-toolbar" role="group" aria-label="Formato del texto">
            <button v-for="tool in tools" :key="tool.command + tool.text" type="button"
              :aria-label="tool.label" :title="tool.label" :disabled="saving" @mousedown.prevent @click="format(tool)">
              {{ tool.text }}
            </button>
          </div>
          <div ref="editor" class="news-form-editor" :contenteditable="!saving" role="textbox"
            aria-labelledby="demo-news-body" aria-multiline="true" aria-required="true"
            @paste.prevent="pasteText" @drop.prevent></div>
        </section>

        <section class="news-form-card" aria-labelledby="news-cover-title">
          <h2 id="news-cover-title">Imagen de portada * (800 × 800)</h2>
          <img v-if="cover" class="news-form-preview" :src="cover" alt="Vista previa de la portada" />
          <label for="demo-news-cover">Elegir portada</label>
          <input id="demo-news-cover" type="file" accept="image/jpeg,image/png,image/webp"
            :disabled="busy || saving" @change="selectImages($event, true)" />
          <p class="news-meta">La imagen se recorta al centro y se ajusta a 800 × 800 px.</p>
        </section>

        <section class="news-form-card" aria-labelledby="news-images-title">
          <h2 id="news-images-title">Imágenes opcionales ({{ gallery.length }} de 5)</h2>
          <ul v-if="gallery.length" class="news-form-thumbs">
            <li v-for="(image, index) in gallery" :key="index">
              <img :src="image.url" :alt="image.alt" />
              <button type="button" :disabled="busy || saving" :aria-label="'Quitar imagen ' + (index + 1)"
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
            {{ editing ? 'Guardar' : (simulated ? 'Guardar noticia de prueba' : 'Publicar noticia') }}
          </button>
        </div>
      </form>
    </template>
    <h1 v-else>La noticia no está disponible</h1>
  </main>
</template>
