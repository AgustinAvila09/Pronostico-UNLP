<script setup>
import { reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ApiError } from '../../api/http'
import { useSessionStore } from '../../stores/session'

const route = useRoute()
const router = useRouter()
const session = useSessionStore()
const form = reactive({
  email: '',
  password: '',
})
const fields = reactive({
  email: '',
  password: '',
})
const formError = ref('')

function resetErrors() {
  fields.email = ''
  fields.password = ''
  formError.value = ''
}

function redirectAfterLogin() {
  const redirect = route.query.redirect
  return typeof redirect === 'string' && redirect.startsWith('/') && !redirect.startsWith('//')
    ? redirect
    : { name: 'forecasts' }
}

async function submitLogin() {
  resetErrors()

  if (!form.email.trim()) fields.email = 'El correo electrónico es obligatorio.'
  if (!form.password) fields.password = 'La contraseña es obligatoria.'
  if (fields.email || fields.password) return

  try {
    await session.login({
      email: form.email.trim(),
      password: form.password,
    })
    await router.replace(redirectAfterLogin())
  } catch (error) {
    if (error instanceof ApiError) {
      fields.email = error.fields.email || ''
      fields.password = error.fields.password || ''
      formError.value = error.message
      return
    }

    formError.value = 'No pudimos iniciar sesión. Intentá nuevamente.'
  }
}

async function cancelLogin() {
  await router.push({ name: 'home' })
}
</script>

<template>
  <main class="auth-page">
    <section class="auth-card" aria-labelledby="login-title">
      <div class="auth-brand">
        <img src="../../assets/forecast/group.png" alt="" />
        <p>Grupo de Pronóstico — UNLP</p>
      </div>

      <h1 id="login-title">Iniciar sesión</h1>
      <p class="auth-intro">Acceso para administradores y pronosticadores.</p>

      <p v-if="session.error" class="form-message form-message-error" role="alert">
        {{ session.error }}
      </p>
      <p v-if="formError" class="form-message form-message-error" role="alert">
        {{ formError }}
      </p>

      <form novalidate @submit.prevent="submitLogin">
        <div class="form-field">
          <label for="email">Correo electrónico</label>
          <input
            id="email"
            v-model="form.email"
            type="email"
            name="email"
            autocomplete="email"
            :aria-invalid="Boolean(fields.email)"
            :aria-describedby="fields.email ? 'email-error' : undefined"
            :disabled="session.loading"
            required
          />
          <p v-if="fields.email" id="email-error" class="field-error">{{ fields.email }}</p>
        </div>

        <div class="form-field">
          <label for="password">Contraseña</label>
          <input
            id="password"
            v-model="form.password"
            type="password"
            name="password"
            autocomplete="current-password"
            :aria-invalid="Boolean(fields.password)"
            :aria-describedby="fields.password ? 'password-error' : undefined"
            :disabled="session.loading"
            required
          />
          <p v-if="fields.password" id="password-error" class="field-error">{{ fields.password }}</p>
        </div>

        <div class="auth-actions">
          <button class="auth-cancel" type="button" :disabled="session.loading" @click="cancelLogin">
            Cancelar
          </button>
          <button class="auth-submit" type="submit" :disabled="session.loading">
            {{ session.loading ? 'Ingresando…' : 'Ingresar' }}
          </button>
        </div>

        <div class="auth-footer">
          <RouterLink class="auth-link" :to="{ name: 'password-recovery' }">
            ¿Olvidaste tu contraseña?
          </RouterLink>
        </div>
      </form>
    </section>
  </main>
</template>

<style scoped>
.auth-brand img {
  height: 2.625rem;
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
