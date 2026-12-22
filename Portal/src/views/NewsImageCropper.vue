<script setup>
import { onBeforeUnmount, onMounted, ref } from 'vue'
import { centeredCrop, cropBounds, drawCrop, imageSize } from '../newsCrop.js'

const props = defineProps({
  image: { type: Object, required: true },
  label: { type: String, required: true },
})
const emit = defineEmits(['apply', 'cancel'])
const dialog = ref(null)
const canvas = ref(null)
const preview = ref(null)
const ready = ref(false)
const saving = ref(false)
const error = ref('')
const crop = ref({ ...(props.image.crop ?? centeredCrop()) })
// Conservamos el original durante esta edición para poder reencuadrar sin perder calidad.
const source = props.image.source ?? props.image.file ?? props.image.url
const controller = new AbortController()
let bitmap
let drag

function render() {
  const bounds = cropBounds(bitmap, crop.value)
  for (const axis of ['x', 'y']) {
    crop.value[axis] = Math.max(-bounds[axis], Math.min(bounds[axis], crop.value[axis]))
  }
  drawCrop(canvas.value, bitmap, crop.value)
  const thumbnail = preview.value
  thumbnail.getContext('2d').drawImage(canvas.value, 0, 0, thumbnail.width, thumbnail.height)
}

onMounted(async () => {
  dialog.value.showModal()
  try {
    let blob = source
    if (typeof source === 'string') {
      const response = await fetch(source, { signal: controller.signal })
      if (!response.ok) throw new Error()
      blob = await response.blob()
    }
    bitmap = await createImageBitmap(blob)
    if (controller.signal.aborted) return bitmap.close()
    render()
    ready.value = true
  } catch {
    error.value = 'No pudimos abrir esta imagen. Volvé a elegir el archivo.'
  }
})

onBeforeUnmount(() => {
  controller.abort()
  bitmap?.close()
  dialog.value.close()
})

function zoomTo(event) {
  const zoom = Number(event.target.value)
  const factor = zoom / crop.value.zoom
  crop.value.x *= factor
  crop.value.y *= factor
  crop.value.zoom = zoom
  render()
}

function rotate() {
  const { x, y, rotation } = crop.value
  Object.assign(crop.value, { x: -y, y: x, rotation: (rotation + 90) % 360 })
  render()
}

function reset() {
  crop.value = centeredCrop()
  render()
}

function startDrag(event) {
  if (!ready.value || saving.value || !event.isPrimary || event.button !== 0) return
  canvas.value.setPointerCapture(event.pointerId)
  drag = { id: event.pointerId, left: event.clientX, top: event.clientY, x: crop.value.x, y: crop.value.y }
}

function moveDrag(event) {
  if (drag?.id !== event.pointerId || saving.value) return
  const ratio = imageSize / canvas.value.getBoundingClientRect().width
  crop.value.x = drag.x + (event.clientX - drag.left) * ratio
  crop.value.y = drag.y + (event.clientY - drag.top) * ratio
  render()
}

function moveWithKeys(event) {
  const offsets = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }
  const offset = offsets[event.key]
  if (!offset || !ready.value || saving.value) return
  event.preventDefault()
  const step = event.shiftKey ? 40 : 8
  crop.value.x += offset[0] * step
  crop.value.y += offset[1] * step
  render()
}

function apply() {
  saving.value = true
  // Flask genera el JPEG definitivo. Enviamos PNG para evitar dos compresiones con pérdida.
  canvas.value.toBlob(blob => {
    if (controller.signal.aborted) return
    saving.value = false
    if (!blob) {
      error.value = 'No pudimos procesar el recorte. Intentá nuevamente.'
      return
    }
    emit('apply', {
      source,
      crop: { ...crop.value },
      file: new File([blob], 'recorte.png', { type: 'image/png' }),
      url: canvas.value.toDataURL('image/jpeg', 0.9),
    })
  }, 'image/png')
}
</script>

<template>
  <dialog ref="dialog" class="crop-dialog" aria-labelledby="crop-title" @cancel.prevent="!saving && emit('cancel')">
    <header>
      <h2 id="crop-title">Recortar {{ label }}</h2>
      <button type="button" class="crop-close" aria-label="Cerrar sin aplicar" :disabled="saving" @click="emit('cancel')">×</button>
    </header>
    <p v-if="error" role="alert">{{ error }}</p>
    <p v-else-if="!ready" role="status">Cargando imagen…</p>
    <div v-show="ready" class="crop-layout">
      <div>
        <div class="crop-frame">
          <canvas ref="canvas" :width="imageSize" :height="imageSize" tabindex="0"
            aria-label="Encuadre de la imagen" aria-describedby="crop-help"
            @pointerdown="startDrag" @pointermove="moveDrag" @lostpointercapture="drag = null"
            @keydown="moveWithKeys"></canvas>
        </div>
        <p id="crop-help">Arrastrá la imagen o usá las flechas del teclado para ajustar el encuadre.</p>
      </div>
      <div class="crop-controls">
        <figure>
          <canvas ref="preview" width="380" height="380" aria-label="Vista previa del recorte"></canvas>
          <figcaption>Vista previa · 800 × 800 px</figcaption>
        </figure>
        <label for="crop-zoom">Zoom <output>{{ Math.round(crop.zoom * 100) }} %</output></label>
        <input id="crop-zoom" type="range" min="1" max="4" step="0.01" :value="crop.zoom" :disabled="saving" @input="zoomTo" />
        <div class="crop-tools">
          <button type="button" class="news-outline" :disabled="saving" @click="rotate">Rotar 90°</button>
          <button type="button" class="news-outline" :disabled="saving" @click="reset">Restablecer</button>
        </div>
      </div>
    </div>
    <footer>
      <button type="button" class="news-back" :disabled="saving" @click="emit('cancel')">Cancelar</button>
      <button type="button" class="news-back" :disabled="!ready || saving" @click="apply">
        {{ saving ? 'Aplicando…' : 'Aplicar recorte' }}
      </button>
    </footer>
  </dialog>
</template>

<style scoped>
.crop-dialog {
  width: min(42rem, calc(100% - 1.5rem));
  max-height: calc(100dvh - 1.5rem);
  overscroll-behavior: contain;
  padding: clamp(.875rem, 3vw, 1.5rem);
  color: #153b5b;
  border: 1px solid #dce5ed;
  border-radius: .875rem;
  box-shadow: 0 1rem 3rem #0b2c4940;
}
.crop-dialog::backdrop { background: #0b2139a8; }
header, footer, label, .crop-tools { display: flex; align-items: center; justify-content: space-between; gap: .5rem; }
h2 { margin: 0; font-size: 1.25rem; }
button { cursor: pointer; font: inherit; min-height: 2.5rem; }
button:disabled { cursor: default; opacity: .6; }
.crop-close { border: 0; border-radius: 50%; width: 2.5rem; font-size: 1.5rem; color: inherit; background: #eef2f7; }
.crop-layout { display: grid; grid-template-columns: minmax(0, 21.25rem) minmax(13.5rem, 1fr); gap: 1.375rem; margin-top: 1rem; }
.crop-frame { position: relative; }
canvas { display: block; width: 100%; border-radius: .625rem; }
.crop-frame canvas { touch-action: none; cursor: grab; }
.crop-frame canvas:active { cursor: grabbing; }
.crop-frame::after {
  content: '';
  position: absolute;
  inset: 0;
  pointer-events: none;
  border-radius: .625rem;
  background: linear-gradient(90deg, transparent calc(100% - 1px), #ffffffad 0) 0 0 / 33.333% 100%,
              linear-gradient(transparent calc(100% - 1px), #ffffffad 0) 0 0 / 100% 33.333%;
  box-shadow: inset 0 0 0 1px #153b5b40;
}
p, figcaption { font-size: .85rem; line-height: 1.4; color: #526474; margin: .5rem 0 0; }
figure { margin: 0 auto 1rem; max-width: 11.875rem; text-align: center; }
figure canvas { border: 2px solid #153b5b; }
label { font-weight: 700; }
input { width: 100%; accent-color: #153b5b; margin: .625rem 0 1rem; cursor: pointer; }
.crop-tools { flex-wrap: wrap; }
.crop-tools button { flex: auto; font-size: .9rem; }
footer { justify-content: flex-end; flex-wrap: wrap; padding-top: 1rem; border-top: 1px solid #dce5ed; margin-top: 1rem; }
@media (max-width: 37rem) {
  .crop-layout { grid-template-columns: minmax(0, 1fr); gap: .875rem; }
  .crop-frame { width: min(100%, 38dvh); margin: auto; }
  figure { display: none; }
  footer button { font-size: .9rem; }
}
</style>
