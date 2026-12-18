<script setup>
import { reactive, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ApiError } from '../../api/http'
import { useSessionStore } from '../../stores/session'

const router = useRouter()
const session = useSessionStore()
const form = reactive({
  first_name: '',
  last_name: '',
})
const fields = reactive({
  first_name: '',
  last_name: '',
})
const formError = ref('')
const status = ref('')
const saving = ref(false)

watch(
  () => session.user,
  (user) => {
    if (!user) return
    form.first_name = user.first_name || ''
    form.last_name = user.last_name || ''
  },
  { immediate: true },
)

function resetErrors() {
  fields.first_name = ''
  fields.last_name = ''
  formError.value = ''
  status.value = ''
}

function validate() {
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
  return !fields.first_name && !fields.last_name
}

async function submitProfile() {
  resetErrors()
  if (!validate()) return

  saving.value = true
  try {
    await session.updateProfile({
      first_name: form.first_name.trim(),
      last_name: form.last_name.trim(),
    })
    status.value = 'Los datos del perfil se actualizaron correctamente.'
  } catch (error) {
    if (error instanceof ApiError) {
      fields.first_name = error.fields.first_name || ''
      fields.last_name = error.fields.last_name || ''
      formError.value = error.message
      return
    }
    formError.value = 'No pudimos actualizar el perfil. Intentá nuevamente.'
  } finally {
    saving.value = false
  }
}

async function cancel() {
  await router.push({ name: 'profile' })
}
</script>

<template>
  <main class="profile-page profile-edit-page">
    <form class="form-card" novalidate @submit.prevent="submitProfile">
      <h4><span class="n">1</span> Editar perfil</h4>

      <div aria-labelledby="profile-edit-title">
        <h2 id="profile-edit-title" class="sr-only">Datos personales</h2>
        <p v-if="formError" class="form-message form-message-error" role="alert">
          {{ formError }}
        </p>
        <p v-if="status" class="form-message form-message-success" role="status">
          {{ status }}
        </p>

        <div class="form-grid c2">
          <div class="field">
            <label for="first-name">Nombre *</label>
            <input
              id="first-name"
              v-model="form.first_name"
              type="text"
              maxlength="50"
              autocomplete="given-name"
              :aria-invalid="Boolean(fields.first_name)"
              :aria-describedby="fields.first_name ? 'first-name-error' : undefined"
              :disabled="saving"
              required
            >
            <p v-if="fields.first_name" id="first-name-error" class="field-error">
              {{ fields.first_name }}
            </p>
          </div>

          <div class="field">
            <label for="last-name">Apellido *</label>
            <input
              id="last-name"
              v-model="form.last_name"
              type="text"
              maxlength="50"
              autocomplete="family-name"
              :aria-invalid="Boolean(fields.last_name)"
              :aria-describedby="fields.last_name ? 'last-name-error' : undefined"
              :disabled="saving"
              required
            >
            <p v-if="fields.last_name" id="last-name-error" class="field-error">
              {{ fields.last_name }}
            </p>
          </div>
        </div>

        <div class="field">
          <label for="email">Correo electrónico</label>
          <input id="email" :value="session.user?.email || ''" type="email" disabled>
          <p class="hint">El correo electrónico no se puede modificar.</p>
        </div>
      </div>

      <div class="profile-actions">
        <button class="btn btn-navy" type="submit" :disabled="saving">
          {{ saving ? 'Guardando…' : 'Guardar cambios' }}
        </button>
        <button class="btn btn-ghost" type="button" :disabled="saving" @click="cancel">
          Cancelar
        </button>
      </div>
    </form>
  </main>
</template>
