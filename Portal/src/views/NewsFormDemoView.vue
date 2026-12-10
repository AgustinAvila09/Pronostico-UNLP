<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { newsDrafts } from '../newsDrafts.js'
import { news } from '../newsFixture.js'
import { useSessionStore } from '../stores/session.js'

const route = useRoute()
const router = useRouter()
const session = useSessionStore()
const insidePanel = route.name !== 'news-form-demo'
const returnRoute = insidePanel
  ? { name: 'panel-news', query: { page: route.query.page } }
  : { name: 'news' }
const demoId = route.params.id || 'new'
const sample = news.find(item => item.id === demoId)
const saved = newsDrafts.get(demoId)
const editing = demoId !== 'new'
const editor = ref(null)
const title = ref(saved?.title ?? sample?.title ?? '')
const cover = ref(saved?.cover ?? sample?.cover ?? '')
const gallery = ref([...(saved?.gallery ?? sample?.gallery.filter(image => image.url) ?? [])])
const busy = ref(false)
const imageError = ref('')
const formError = ref('')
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

onMounted(() => {
  if (!editor.value) return
  if (saved?.bodyHtml) editor.value.innerHTML = saved.bodyHtml
  else editor.value.textContent = saved?.body ?? sample?.body ?? ''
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
  if (!files.length || busy.value) return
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
      images.push({ url: await squareImage(file), alt: file.name })
    }
    if (isCover) cover.value = images[0].url
    else gallery.value.push(...images)
  } catch (error) {
    imageError.value = error instanceof Error ? error.message : 'No se pudo abrir la imagen.'
  } finally {
    busy.value = false
  }
}

function save() {
  if (busy.value) return
  formError.value = ''
  status.value = ''
  if (!title.value.trim() || !editor.value.textContent.trim() || !cover.value) {
    formError.value = 'Completá el título, el cuerpo y la portada.'
    return
  }
  const original = saved ?? sample
  const id = !editing && insidePanel ? crypto.randomUUID() : demoId
  const now = new Date().toISOString()
  const editorName = session.user?.name ?? 'Pronosticador de prueba'
  newsDrafts.set(id, {
    ...original,
    id,
    title: title.value.trim(),
    body: editor.value.innerText.trim(),
    bodyHtml: editor.value.innerHTML,
    cover: cover.value,
    gallery: [...gallery.value],
    author: original?.author ?? editorName,
    date: original?.date ?? now,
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
    <p><RouterLink :to="returnRoute">{{ insidePanel ? '← Gestión de noticias' : '← Noticias públicas' }}</RouterLink></p>
    <template v-if="!editing || saved || sample">
      <h1>{{ editing ? 'Editar noticia' : 'Crear noticia' }}</h1>
      <p class="news-intro">
        {{ insidePanel
          ? 'Los cambios aparecen en el portal simulado de esta sesión.'
          : 'Formulario de prueba. Los cambios se guardan en esta sesión.' }}
      </p>
      <form class="news-form" @submit.prevent="save">
        <section class="news-form-card" aria-labelledby="news-content-title">
          <h2 id="news-content-title">Contenido</h2>
          <label for="demo-news-title">Título *</label>
          <input id="demo-news-title" v-model="title" maxlength="200" required />
          <span id="demo-news-body">Cuerpo (texto enriquecido) *</span>
          <div class="news-form-toolbar" role="group" aria-label="Formato del texto">
            <button v-for="tool in tools" :key="tool.command + tool.text" type="button"
              :aria-label="tool.label" :title="tool.label" @mousedown.prevent @click="format(tool)">
              {{ tool.text }}
            </button>
          </div>
          <div ref="editor" class="news-form-editor" contenteditable="true" role="textbox"
            aria-labelledby="demo-news-body" aria-multiline="true" aria-required="true"
            @paste.prevent="pasteText" @drop.prevent></div>
        </section>

        <section class="news-form-card" aria-labelledby="news-cover-title">
          <h2 id="news-cover-title">Imagen de portada * (800 × 800)</h2>
          <img v-if="cover" class="news-form-preview" :src="cover" alt="Vista previa de la portada" />
          <label for="demo-news-cover">Elegir portada</label>
          <input id="demo-news-cover" type="file" accept="image/jpeg,image/png,image/webp"
            :disabled="busy" @change="selectImages($event, true)" />
          <p class="news-meta">La imagen se recorta al centro y se ajusta a 800 × 800 px.</p>
        </section>

        <section class="news-form-card" aria-labelledby="news-images-title">
          <h2 id="news-images-title">Imágenes opcionales ({{ gallery.length }} de 5)</h2>
          <ul v-if="gallery.length" class="news-form-thumbs">
            <li v-for="(image, index) in gallery" :key="index">
              <img :src="image.url" :alt="image.alt" />
              <button type="button" :disabled="busy" :aria-label="'Quitar imagen ' + (index + 1)"
                @click="gallery.splice(index, 1)">Quitar</button>
            </li>
          </ul>
          <label for="demo-news-gallery">Agregar imágenes</label>
          <input id="demo-news-gallery" type="file" accept="image/jpeg,image/png,image/webp" multiple
            :disabled="busy || available === 0" @change="selectImages($event, false)" />
          <p v-if="imageError" role="alert">{{ imageError }}</p>
        </section>

        <p v-if="busy" role="status">Procesando imágenes…</p>
        <p v-if="formError" role="alert">{{ formError }}</p>
        <p v-if="status" role="status">{{ status }}</p>
        <div class="news-form-actions">
          <RouterLink :to="returnRoute">Cancelar</RouterLink>
          <button class="news-back" type="submit" :disabled="busy">
            {{ editing ? 'Guardar cambios de prueba' : 'Guardar noticia de prueba' }}
          </button>
        </div>
      </form>
    </template>
    <h1 v-else>La noticia de prueba no está disponible</h1>
  </main>
</template>
