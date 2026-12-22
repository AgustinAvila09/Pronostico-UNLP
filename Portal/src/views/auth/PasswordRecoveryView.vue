<script setup>
import { ref } from 'vue'
import { ApiError, apiRequest } from '../../api/http'

const DEFAULT_SUCCESS_MESSAGE = 'Si el correo corresponde a una cuenta, se envió una contraseña temporal.'
const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/

const email = ref('')
const emailError = ref('')
const formError = ref('')
const successMessage = ref('')
const loading = ref(false)
const submitted = ref(false)

async function submitRecovery() {
  emailError.value = ''
  formError.value = ''

  const trimmedEmail = email.value.trim().toLowerCase()
  if (!trimmedEmail) {
    emailError.value = 'El correo electrónico es obligatorio.'
    return
  }
  if (!EMAIL_RE.test(trimmedEmail)) {
    emailError.value = 'El correo electrónico no es válido.'
    return
  }

  loading.value = true
  try {
    const response = await apiRequest('/auth/password/recover', {
      method: 'POST',
      body: { email: trimmedEmail },
    })
    successMessage.value = response?.message || DEFAULT_SUCCESS_MESSAGE
    submitted.value = true
  } catch (error) {
    if (error instanceof ApiError) {
      emailError.value = error.fields.email || ''
      if (!emailError.value) {
        formError.value = error.status >= 500 || error.status === 0
          ? 'Ocurrió un problema en el servicio de correo. Intentá nuevamente más tarde.'
          : error.message
      }
      return
    }
    formError.value = 'Ocurrió un problema en el servicio de correo. Intentá nuevamente más tarde.'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <main class="auth-page">
    <section class="auth-card" aria-labelledby="recover-title">
      <div class="auth-brand">
        <span class="auth-brand-mark" aria-hidden="true">✳</span>
        <p>Grupo de Pronóstico — UNLP</p>
      </div>

      <h1 id="recover-title">Recuperar contraseña</h1>

      <template v-if="submitted">
        <p class="form-message form-message-success" role="status">
          {{ successMessage }}
        </p>
        <RouterLink class="auth-submit auth-submit-link" :to="{ name: 'login' }">
          Volver a iniciar sesión
        </RouterLink>
      </template>

      <template v-else>
        <p class="auth-intro">
          Ingresá tu correo electrónico y te enviaremos una contraseña temporal.
        </p>

        <p v-if="formError" class="form-message form-message-error" role="alert">
          {{ formError }}
        </p>

        <form novalidate @submit.prevent="submitRecovery">
          <div class="form-field">
            <label for="recover-email">Correo electrónico</label>
            <input
              id="recover-email"
              v-model="email"
              type="email"
              name="email"
              autocomplete="email"
              placeholder="nombre@fcaglp.unlp.edu.ar"
              :aria-invalid="Boolean(emailError)"
              :aria-describedby="emailError ? 'recover-email-error' : undefined"
              :disabled="loading"
              required
            />
            <p v-if="emailError" id="recover-email-error" class="field-error">
              {{ emailError }}
            </p>
          </div>

          <button class="auth-submit auth-submit-full" type="submit" :disabled="loading">
            {{ loading ? 'Enviando…' : 'Enviar contraseña temporal' }}
          </button>
        </form>

        <div class="auth-footer">
          <RouterLink class="auth-link" :to="{ name: 'login' }">
            ← Volver a iniciar sesión
          </RouterLink>
        </div>
      </template>
    </section>
  </main>
</template>

<style scoped>
.auth-submit-full {
  width: 100%;
}

.auth-submit-link {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 100%;
  text-decoration: none;
}

.auth-footer {
  margin-top: 1rem;
  text-align: center;
}

.auth-link {
  color: #153b5b;
  font-size: 0.875rem;
  font-weight: 600;
  text-decoration: none;
}

.auth-link:hover,
.auth-link:focus-visible {
  text-decoration: underline;
}
</style>
