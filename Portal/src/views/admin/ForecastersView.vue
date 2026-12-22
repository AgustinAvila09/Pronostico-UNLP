<script setup>
import { computed, onBeforeUnmount, reactive, ref, watch } from 'vue'
import { ApiError } from '../../api/http'
import {
  createForecaster,
  deleteForecaster,
  listForecasters,
} from '../../admin/forecastersApi'
import { useSessionStore } from '../../stores/session'

const session = useSessionStore()
const forecasters = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = 15
const loading = ref(true)
const error = ref('')
const createDialogOpen = ref(false)
const successDialogOpen = ref(false)
const selectedForecaster = ref(null)
const deleting = ref(false)
const deleteError = ref('')
const saving = ref(false)
const formError = ref('')
const form = reactive({
  first_name: '',
  last_name: '',
  email: '',
})
const fields = reactive({
  first_name: '',
  last_name: '',
  email: '',
})
let requestController

const pageCount = computed(() => Math.max(1, Math.ceil(total.value / pageSize)))
const firstVisible = computed(() => total.value ? (page.value - 1) * pageSize + 1 : 0)
const lastVisible = computed(() => Math.min(page.value * pageSize, total.value))
const pageNumbers = computed(() => {
  const start = Math.max(1, Math.min(page.value - 2, pageCount.value - 4))
  const end = Math.min(pageCount.value, start + 4)
  return Array.from({ length: end - start + 1 }, (_, index) => start + index)
})

function resetCreateForm() {
  form.first_name = ''
  form.last_name = ''
  form.email = ''
  fields.first_name = ''
  fields.last_name = ''
  fields.email = ''
  formError.value = ''
}

function openCreateDialog() {
  resetCreateForm()
  createDialogOpen.value = true
}

function closeCreateDialog() {
  if (!saving.value) createDialogOpen.value = false
}

function validateCreateForm() {
  fields.first_name = !form.first_name.trim()
    ? 'El nombre es obligatorio.'
    : form.first_name.trim().length > 50
      ? 'El nombre admite hasta 50 caracteres.'
      : ''
  fields.last_name = !form.last_name.trim()
    ? 'El apellido es obligatorio.'
    : form.last_name.trim().length > 50
      ? 'El apellido admite hasta 50 caracteres.'
      : ''
  fields.email = !form.email.trim()
    ? 'El correo electrónico es obligatorio.'
    : !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(form.email.trim())
      ? 'El correo electrónico no es válido.'
      : ''
  return !fields.first_name && !fields.last_name && !fields.email
}

async function loadForecasters() {
  requestController?.abort()
  requestController = new AbortController()
  const { signal } = requestController
  loading.value = true
  error.value = ''

  try {
    const result = await listForecasters({ page: page.value, perPage: pageSize }, signal)
    if (signal.aborted) return
    forecasters.value = result.items
    total.value = result.total
    if (page.value > pageCount.value) page.value = pageCount.value
  } catch (failure) {
    if (!signal.aborted) {
      error.value = failure.message || 'No pudimos cargar los pronosticadores.'
    }
  } finally {
    if (!signal.aborted) loading.value = false
  }
}

async function submitForecaster() {
  if (!validateCreateForm()) return

  saving.value = true
  formError.value = ''
  try {
    await createForecaster({
      first_name: form.first_name.trim(),
      last_name: form.last_name.trim(),
      email: form.email.trim().toLowerCase(),
    }, session.csrfToken)
    createDialogOpen.value = false
    successDialogOpen.value = true
    await loadForecasters()
  } catch (failure) {
    if (failure instanceof ApiError) {
      fields.first_name = failure.fields.first_name || ''
      fields.last_name = failure.fields.last_name || ''
      fields.email = failure.fields.email || ''
      formError.value = failure.message
      return
    }
    formError.value = 'No pudimos crear el pronosticador. Intentá nuevamente.'
  } finally {
    saving.value = false
  }
}

async function confirmDelete() {
  if (!selectedForecaster.value || deleting.value) return

  deleting.value = true
  deleteError.value = ''
  try {
    await deleteForecaster(selectedForecaster.value.id, session.csrfToken)
    selectedForecaster.value = null
    await loadForecasters()
  } catch (failure) {
    deleteError.value = failure.message || 'No pudimos eliminar el pronosticador.'
  } finally {
    deleting.value = false
  }
}

watch(page, loadForecasters, { immediate: true })
onBeforeUnmount(() => requestController?.abort())
</script>

<template>
  <main class="forecasters-page">
    <header class="admin-top private-page-header">
      <div>
        <h3>Pronosticadores</h3>
        <div class="sub">Orden por apellido y nombre</div>
      </div>
      <button
        class="btn btn-navy"
        type="button"
        :disabled="session.requiresPasswordChange"
        @click="openCreateDialog"
      >
        + Nuevo pronosticador
      </button>
    </header>

    <p v-if="loading" class="forecasters-state" role="status">Cargando pronosticadores…</p>
    <div v-else-if="error" class="forecasters-state forecasters-error" role="alert">
      <p>{{ error }}</p>
      <button class="btn btn-outline" type="button" @click="loadForecasters">Reintentar</button>
    </div>
    <div v-else-if="!forecasters.length" class="forecasters-state" role="status">
      Todavía no hay pronosticadores cargados.
    </div>

    <template v-else>
      <div class="forecasters-table-wrap">
        <table class="forecasters-table">
          <thead>
            <tr>
              <th scope="col">Nombre</th>
              <th scope="col">Apellido</th>
              <th scope="col">Correo</th>
              <th scope="col" class="forecasters-actions-heading">Acciones</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="forecaster in forecasters" :key="forecaster.id">
              <td data-label="Nombre">{{ forecaster.first_name }}</td>
              <td data-label="Apellido">{{ forecaster.last_name }}</td>
              <td data-label="Correo">{{ forecaster.email }}</td>
              <td data-label="Acciones">
                <button
                  class="btn btn-red btn-sm"
                  type="button"
                  @click="selectedForecaster = forecaster"
                >
                  Eliminar
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <footer class="forecasters-footer">
        <span>
          Mostrando {{ firstVisible }}–{{ lastVisible }} de {{ total }} pronosticadores
        </span>
        <nav class="forecasters-pagination" aria-label="Paginación de pronosticadores">
          <button
            type="button"
            aria-label="Página anterior"
            :disabled="page <= 1 || loading"
            @click="page -= 1"
          >
            ‹
          </button>
          <button
            v-for="number in pageNumbers"
            :key="number"
            type="button"
            :aria-current="number === page ? 'page' : undefined"
            :disabled="loading"
            @click="page = number"
          >
            {{ number }}
          </button>
          <button
            type="button"
            aria-label="Página siguiente"
            :disabled="page >= pageCount || loading"
            @click="page += 1"
          >
            ›
          </button>
        </nav>
      </footer>
    </template>

    <div v-if="createDialogOpen" class="forecasters-dialog-backdrop">
      <section
        class="forecasters-dialog"
        role="dialog"
        aria-modal="true"
        aria-labelledby="create-forecaster-title"
      >
        <h2 id="create-forecaster-title">👤 Nuevo pronosticador</h2>

        <p v-if="formError" class="form-message form-message-error" role="alert">
          {{ formError }}
        </p>

        <form novalidate @submit.prevent="submitForecaster">
          <div class="field">
            <label for="forecaster-first-name">Nombre *</label>
            <input
              id="forecaster-first-name"
              v-model="form.first_name"
              type="text"
              maxlength="50"
              placeholder="Máx. 50 caracteres"
              autocomplete="given-name"
              :aria-invalid="Boolean(fields.first_name)"
              :aria-describedby="fields.first_name ? 'forecaster-first-name-error' : undefined"
              :disabled="saving"
              required
            >
            <p v-if="fields.first_name" id="forecaster-first-name-error" class="field-error">
              {{ fields.first_name }}
            </p>
          </div>

          <div class="field">
            <label for="forecaster-last-name">Apellido *</label>
            <input
              id="forecaster-last-name"
              v-model="form.last_name"
              type="text"
              maxlength="50"
              placeholder="Máx. 50 caracteres"
              autocomplete="family-name"
              :aria-invalid="Boolean(fields.last_name)"
              :aria-describedby="fields.last_name ? 'forecaster-last-name-error' : undefined"
              :disabled="saving"
              required
            >
            <p v-if="fields.last_name" id="forecaster-last-name-error" class="field-error">
              {{ fields.last_name }}
            </p>
          </div>

          <div class="field">
            <label for="forecaster-email">Correo electrónico *</label>
            <input
              id="forecaster-email"
              v-model="form.email"
              type="email"
              placeholder="nombre@fcaglp.unlp.edu.ar"
              autocomplete="email"
              :aria-invalid="Boolean(fields.email)"
              :aria-describedby="fields.email ? 'forecaster-email-error' : undefined"
              :disabled="saving"
              required
            >
            <p v-if="fields.email" id="forecaster-email-error" class="field-error">
              {{ fields.email }}
            </p>
            <p class="hint">Debe ser único, incluso para usuarios dados de baja.</p>
          </div>

          <p class="form-message form-message-info">
            Se generará una contraseña temporal y se enviará por correo al nuevo usuario.
          </p>

          <div class="forecasters-dialog-actions">
            <button class="btn btn-ghost" type="button" :disabled="saving" @click="closeCreateDialog">
              Cancelar
            </button>
            <button class="btn btn-navy" type="submit" :disabled="saving">
              {{ saving ? 'Creando…' : 'Crear pronosticador' }}
            </button>
          </div>
        </form>
      </section>
    </div>

    <div v-if="selectedForecaster" class="forecasters-dialog-backdrop">
      <section
        class="forecasters-dialog"
        role="alertdialog"
        aria-modal="true"
        aria-labelledby="delete-forecaster-title"
        aria-describedby="delete-forecaster-description"
      >
        <h2 id="delete-forecaster-title">🗑️ Eliminar pronosticador</h2>
        <p id="delete-forecaster-description">
          ¿Confirma la acción? Se dará de baja la cuenta de
          <strong>{{ selectedForecaster.first_name }} {{ selectedForecaster.last_name }}</strong>:
          no podrá iniciar sesión y sus sesiones activas se cerrarán. Sus pronósticos y noticias
          se conservan mostrando su autor.
        </p>
        <p v-if="deleteError" class="form-message form-message-error" role="alert">
          {{ deleteError }}
        </p>
        <div class="forecasters-dialog-actions">
          <button
            class="btn btn-ghost"
            type="button"
            :disabled="deleting"
            @click="selectedForecaster = null"
          >
            Cancelar
          </button>
          <button
            class="btn btn-red"
            type="button"
            :disabled="deleting"
            @click="confirmDelete"
          >
            {{ deleting ? 'Eliminando…' : 'Confirmar' }}
          </button>
        </div>
      </section>
    </div>

    <div v-if="successDialogOpen" class="forecasters-dialog-backdrop">
      <section
        class="forecasters-dialog"
        role="dialog"
        aria-modal="true"
        aria-labelledby="created-forecaster-title"
      >
        <h2 id="created-forecaster-title">✅ Pronosticador creado</h2>
        <p class="form-message form-message-success">
          Los cambios se guardaron correctamente. Se envió la contraseña temporal al correo
          del nuevo usuario.
        </p>
        <div class="forecasters-dialog-actions">
          <button
            class="btn btn-navy"
            type="button"
            @click="successDialogOpen = false"
          >
            Cerrar
          </button>
        </div>
      </section>
    </div>
  </main>
</template>
