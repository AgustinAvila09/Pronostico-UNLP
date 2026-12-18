<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ApiError } from '../../api/http'
import { useSessionStore } from '../../stores/session'

const router = useRouter()
const session = useSessionStore()
const form = reactive({
  current_password: '',
  new_password: '',
  new_password_confirmation: '',
})
const fields = reactive({
  current_password: '',
  new_password: '',
  new_password_confirmation: '',
})
const visible = reactive({
  current_password: false,
  new_password: false,
  new_password_confirmation: false,
})
const formError = ref('')
const status = ref('')
const saving = ref(false)

function resetErrors() {
  fields.current_password = ''
  fields.new_password = ''
  fields.new_password_confirmation = ''
  formError.value = ''
  status.value = ''
}

function validate() {
  fields.current_password = form.current_password
    ? ''
    : 'La contraseña actual es obligatoria.'
  fields.new_password = !form.new_password
    ? 'La contraseña nueva es obligatoria.'
    : form.new_password.length < 8
      ? 'La contraseña debe tener al menos 8 caracteres.'
      : ''
  fields.new_password_confirmation = !form.new_password_confirmation
    ? 'Repetí la contraseña nueva.'
    : form.new_password_confirmation !== form.new_password
      ? 'Las contraseñas no coinciden.'
      : ''

  return !fields.current_password
    && !fields.new_password
    && !fields.new_password_confirmation
}

async function submitPassword() {
  resetErrors()
  if (!validate()) return

  saving.value = true
  try {
    await session.changePassword({ ...form })
    form.current_password = ''
    form.new_password = ''
    form.new_password_confirmation = ''
    visible.current_password = false
    visible.new_password = false
    visible.new_password_confirmation = false
    status.value = 'La contraseña se cambió correctamente.'
  } catch (error) {
    if (error instanceof ApiError) {
      fields.current_password = error.fields.current_password || ''
      fields.new_password = error.fields.new_password || ''
      fields.new_password_confirmation = error.fields.new_password_confirmation || ''
      formError.value = error.message
      return
    }
    formError.value = 'No pudimos cambiar la contraseña. Intentá nuevamente.'
  } finally {
    saving.value = false
  }
}

function toggleVisibility(field) {
  visible[field] = !visible[field]
}

async function cancel() {
  await router.push({ name: 'profile' })
}
</script>

<template>
  <main class="profile-page profile-password-page">
    <form class="form-card" novalidate @submit.prevent="submitPassword">
      <h4><span class="n">2</span> Cambiar contraseña</h4>

      <p v-if="formError" class="form-message form-message-error" role="alert">
        {{ formError }}
      </p>
      <p v-if="status" class="form-message form-message-success" role="status">
        {{ status }}
      </p>

      <div class="field">
        <label for="current-password">Contraseña actual *</label>
        <div class="password-input">
          <input
            id="current-password"
            v-model="form.current_password"
            :type="visible.current_password ? 'text' : 'password'"
            autocomplete="current-password"
            :aria-invalid="Boolean(fields.current_password)"
            :aria-describedby="fields.current_password ? 'current-password-error' : undefined"
            :disabled="saving"
            required
          >
          <button
            type="button"
            :aria-label="visible.current_password ? 'Ocultar contraseña actual' : 'Mostrar contraseña actual'"
            :aria-pressed="visible.current_password"
            :disabled="saving"
            @click="toggleVisibility('current_password')"
          >
            <svg viewBox="0 0 24 24" aria-hidden="true">
              <path d="M2.5 12s3.5-6 9.5-6 9.5 6 9.5 6-3.5 6-9.5 6-9.5-6-9.5-6Z" />
              <circle cx="12" cy="12" r="2.5" />
              <path v-if="visible.current_password" d="M4 4l16 16" />
            </svg>
          </button>
        </div>
        <p v-if="fields.current_password" id="current-password-error" class="field-error">
          {{ fields.current_password }}
        </p>
      </div>

      <div class="form-grid c2">
        <div class="field">
          <label for="new-password">Contraseña nueva *</label>
          <div class="password-input">
            <input
              id="new-password"
              v-model="form.new_password"
              :type="visible.new_password ? 'text' : 'password'"
              autocomplete="new-password"
              minlength="8"
              :aria-invalid="Boolean(fields.new_password)"
              :aria-describedby="fields.new_password ? 'new-password-error' : undefined"
              :disabled="saving"
              required
            >
            <button
              type="button"
              :aria-label="visible.new_password ? 'Ocultar contraseña nueva' : 'Mostrar contraseña nueva'"
              :aria-pressed="visible.new_password"
              :disabled="saving"
              @click="toggleVisibility('new_password')"
            >
              <svg viewBox="0 0 24 24" aria-hidden="true">
                <path d="M2.5 12s3.5-6 9.5-6 9.5 6 9.5 6-3.5 6-9.5 6-9.5-6-9.5-6Z" />
                <circle cx="12" cy="12" r="2.5" />
                <path v-if="visible.new_password" d="M4 4l16 16" />
              </svg>
            </button>
          </div>
          <p v-if="fields.new_password" id="new-password-error" class="field-error">
            {{ fields.new_password }}
          </p>
          <p class="hint">La contraseña debe tener al menos 8 caracteres.</p>
        </div>

        <div class="field">
          <label for="new-password-confirmation">Repetir contraseña nueva *</label>
          <div class="password-input">
            <input
              id="new-password-confirmation"
              v-model="form.new_password_confirmation"
              :type="visible.new_password_confirmation ? 'text' : 'password'"
              autocomplete="new-password"
              minlength="8"
              :aria-invalid="Boolean(fields.new_password_confirmation)"
              :aria-describedby="fields.new_password_confirmation
                ? 'new-password-confirmation-error'
                : undefined"
              :disabled="saving"
              required
            >
            <button
              type="button"
              :aria-label="visible.new_password_confirmation
                ? 'Ocultar repetición de contraseña'
                : 'Mostrar repetición de contraseña'"
              :aria-pressed="visible.new_password_confirmation"
              :disabled="saving"
              @click="toggleVisibility('new_password_confirmation')"
            >
              <svg viewBox="0 0 24 24" aria-hidden="true">
                <path d="M2.5 12s3.5-6 9.5-6 9.5 6 9.5 6-3.5 6-9.5 6-9.5-6-9.5-6Z" />
                <circle cx="12" cy="12" r="2.5" />
                <path v-if="visible.new_password_confirmation" d="M4 4l16 16" />
              </svg>
            </button>
          </div>
          <p
            v-if="fields.new_password_confirmation"
            id="new-password-confirmation-error"
            class="field-error"
          >
            {{ fields.new_password_confirmation }}
          </p>
        </div>
      </div>

      <div class="profile-actions">
        <button class="btn btn-navy" type="submit" :disabled="saving">
          {{ saving ? 'Guardando…' : 'Cambiar contraseña' }}
        </button>
        <button class="btn btn-ghost" type="button" :disabled="saving" @click="cancel">
          Cancelar
        </button>
      </div>
    </form>
  </main>
</template>
