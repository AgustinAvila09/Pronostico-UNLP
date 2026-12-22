<script setup>
import { computed, onBeforeUnmount, reactive, ref } from 'vue'
import { ApiError } from '../../api/http'
import {
  getContactSettings,
  updateContactSettings,
} from '../../admin/settingsApi'
import { useSessionStore } from '../../stores/session'

const session = useSessionStore()
const loading = ref(true)
const saving = ref(false)
const error = ref('')
const formError = ref('')
const successMessage = ref('')
const form = reactive({
  email: '',
  instagram_url: '',
  youtube_url: '',
})
const fields = reactive({
  email: '',
  instagram_url: '',
  youtube_url: '',
})

let requestController

const previewContact = computed(() => {
  const email = form.email.trim()
  return {
    email,
    emailHref: /^[^\s@?#]+@[^\s@?#]+\.[^\s@?#]+$/.test(email)
      ? `mailto:${encodeURIComponent(email).replace('%40', '@')}`
      : '',
    instagramUrl: validSocialUrl(form.instagram_url.trim(), ['instagram.com'])
      ? form.instagram_url.trim()
      : '',
    youtubeUrl: validSocialUrl(form.youtube_url.trim(), ['youtube.com', 'youtu.be'])
      ? form.youtube_url.trim()
      : '',
  }
})

function validSocialUrl(value, domains) {
  if (!value) return true
  try {
    const url = new URL(value)
    return ['http:', 'https:'].includes(url.protocol)
      && domains.some(domain =>
        url.hostname === domain || url.hostname.endsWith(`.${domain}`),
      )
  } catch {
    return false
  }
}

function clearErrors() {
  fields.email = ''
  fields.instagram_url = ''
  fields.youtube_url = ''
  formError.value = ''
}

function validateForm() {
  const email = form.email.trim()
  fields.email = !email
    ? 'El correo electrónico es obligatorio.'
    : email.length > 255 || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)
      ? 'El correo electrónico no es válido.'
      : ''
  fields.instagram_url = validSocialUrl(form.instagram_url.trim(), ['instagram.com'])
    ? ''
    : 'Ingresá un enlace válido de instagram.com.'
  fields.youtube_url = validSocialUrl(form.youtube_url.trim(), ['youtube.com', 'youtu.be'])
    ? ''
    : 'Ingresá un enlace válido de youtube.com o youtu.be.'

  return !fields.email && !fields.instagram_url && !fields.youtube_url
}

async function loadContactSettings() {
  requestController?.abort()
  requestController = new AbortController()
  const { signal } = requestController
  loading.value = true
  error.value = ''

  try {
    const settings = await getContactSettings(signal)
    if (signal.aborted) return
    form.email = settings.email || ''
    form.instagram_url = settings.instagram_url || ''
    form.youtube_url = settings.youtube_url || ''
    clearErrors()
    successMessage.value = ''
  } catch (failure) {
    if (!signal.aborted) {
      error.value = failure.message || 'No pudimos cargar los datos institucionales.'
    }
  } finally {
    if (!signal.aborted) loading.value = false
  }
}

async function submitContactSettings() {
  if (!validateForm()) return

  saving.value = true
  clearErrors()
  successMessage.value = ''
  try {
    await updateContactSettings({
      email: form.email.trim().toLowerCase(),
      instagram_url: form.instagram_url.trim(),
      youtube_url: form.youtube_url.trim(),
    }, session.csrfToken)
    successMessage.value = 'Los datos institucionales se guardaron correctamente.'
  } catch (failure) {
    if (failure instanceof ApiError) {
      fields.email = failure.fields.email || ''
      fields.instagram_url = failure.fields.instagram_url || ''
      fields.youtube_url = failure.fields.youtube_url || ''
      formError.value = failure.message
      return
    }
    formError.value = 'No pudimos guardar los datos institucionales. Intentá nuevamente.'
  } finally {
    saving.value = false
  }
}

function cancelChanges() {
  if (!saving.value) loadContactSettings()
}

onBeforeUnmount(() => requestController?.abort())
loadContactSettings()
</script>

<template>
  <main class="institutional-page">
    <header class="private-page-header">
      <div>
        <h1>Datos institucionales</h1>
        <p class="sub">
          Vista previa del portal público y formulario para editar la información
        </p>
      </div>
      <a class="btn btn-outline" href="/institucional" target="_blank" rel="noopener">
        Ver portal público
      </a>
    </header>

    <p v-if="loading" class="institutional-admin-state" role="status">
      Cargando datos institucionales…
    </p>
    <div v-else-if="error" class="institutional-admin-state institutional-admin-error" role="alert">
      <p>{{ error }}</p>
      <button class="btn btn-outline" type="button" @click="loadContactSettings">
        Reintentar
      </button>
    </div>

    <template v-else>
      <section class="institutional-preview" aria-labelledby="institutional-preview-title">
        <h2 id="institutional-preview-title">Vista previa del portal público</h2>
        <div class="institutional-preview-grid">
          <section>
            <h3>Quiénes somos</h3>
            <div class="institutional-preview-about">
              <p>
                Somos un equipo de docentes, investigadores y estudiantes de la
                <strong>
                  Facultad de Ciencias Astronómicas y Geofísicas de la Universidad Nacional de La Plata
                </strong>.
              </p>
              <p>
                Elaboramos pronósticos y compartimos información meteorológica con la comunidad
                bonaerense.
              </p>
              <h4>Directores</h4>
              <ul>
                <li>Dr. Alejandro Godoy</li>
                <li>Lic. Horacio Sarochar</li>
              </ul>
            </div>
          </section>

          <section>
            <h3>Contacto</h3>
            <div class="institutional-preview-contact">
              <p>Consultas, charlas para escuelas o reportes meteorológicos.</p>
              <p v-if="previewContact.email" class="institutional-preview-email">
                <a :href="previewContact.emailHref">{{ previewContact.email }}</a>
              </p>
              <p v-else class="institutional-preview-empty">
                Por el momento no hay un correo de contacto disponible.
              </p>
              <div
                v-if="previewContact.instagramUrl || previewContact.youtubeUrl"
                class="institutional-preview-networks"
              >
                <a
                  v-if="previewContact.instagramUrl"
                  :href="previewContact.instagramUrl"
                  target="_blank"
                  rel="noopener"
                >
                  Instagram
                </a>
                <a
                  v-if="previewContact.youtubeUrl"
                  :href="previewContact.youtubeUrl"
                  target="_blank"
                  rel="noopener"
                >
                  YouTube
                </a>
              </div>
            </div>
          </section>
        </div>
      </section>

      <section class="institutional-admin-card" aria-labelledby="institutional-form-title">
        <h2 id="institutional-form-title">Editar información de contacto</h2>
        <p v-if="successMessage" class="form-message form-message-success" role="status">
          {{ successMessage }}
        </p>
        <p v-if="formError" class="form-message form-message-error" role="alert">
          {{ formError }}
        </p>

        <form novalidate @submit.prevent="submitContactSettings">
          <div class="field">
            <label for="institutional-email">Correo electrónico de contacto *</label>
            <input
              id="institutional-email"
              v-model="form.email"
              type="email"
              maxlength="255"
              autocomplete="email"
              placeholder="contacto@fcaglp.unlp.edu.ar"
              :aria-invalid="Boolean(fields.email)"
              :aria-describedby="fields.email ? 'institutional-email-error' : undefined"
              :disabled="saving"
              required
            >
            <p v-if="fields.email" id="institutional-email-error" class="field-error">
              {{ fields.email }}
            </p>
          </div>

          <div class="field">
            <label for="institutional-instagram">Instagram (link)</label>
            <input
              id="institutional-instagram"
              v-model="form.instagram_url"
              type="url"
              maxlength="255"
              placeholder="https://www.instagram.com/grupopronostico.unlp"
              :aria-invalid="Boolean(fields.instagram_url)"
              :aria-describedby="
                fields.instagram_url ? 'institutional-instagram-error' : undefined
              "
              :disabled="saving"
            >
            <p
              v-if="fields.instagram_url"
              id="institutional-instagram-error"
              class="field-error"
            >
              {{ fields.instagram_url }}
            </p>
          </div>

          <div class="field">
            <label for="institutional-youtube">YouTube (link)</label>
            <input
              id="institutional-youtube"
              v-model="form.youtube_url"
              type="url"
              maxlength="255"
              placeholder="https://www.youtube.com/@grupopronosticounlp"
              :aria-invalid="Boolean(fields.youtube_url)"
              :aria-describedby="
                fields.youtube_url ? 'institutional-youtube-error' : undefined
              "
              :disabled="saving"
            >
            <p
              v-if="fields.youtube_url"
              id="institutional-youtube-error"
              class="field-error"
            >
              {{ fields.youtube_url }}
            </p>
          </div>

          <p class="form-message form-message-info">
            Los campos de redes son opcionales: si quedan vacíos, no se muestran en el portal.
          </p>

          <div class="institutional-admin-actions">
            <button
              class="btn btn-ghost"
              type="button"
              :disabled="saving"
              @click="cancelChanges"
            >
              Cancelar
            </button>
            <button class="btn btn-navy" type="submit" :disabled="saving">
              {{ saving ? 'Guardando…' : 'Guardar cambios' }}
            </button>
          </div>
        </form>
      </section>
    </template>
  </main>
</template>
