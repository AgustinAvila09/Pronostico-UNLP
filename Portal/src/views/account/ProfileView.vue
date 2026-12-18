<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { useSessionStore } from '../../stores/session'

const route = useRoute()
const session = useSessionStore()
const profileUpdated = computed(() => route.query.updated === '1')
</script>

<template>
  <main class="profile-page">
    <div class="admin-top">
      <div>
        <h3>Mi perfil</h3>
        <div class="sub">Datos de la cuenta</div>
      </div>
    </div>

    <section class="form-card" aria-labelledby="profile-data-title">
      <h2 id="profile-data-title" class="sr-only">Información personal</h2>
      <p v-if="profileUpdated" class="form-message form-message-success" role="status">
        Los datos del perfil se actualizaron correctamente.
      </p>
      <div class="kv">
        <b>Nombre</b><span>{{ session.user?.first_name || '—' }}</span>
        <b>Apellido</b><span>{{ session.user?.last_name || '—' }}</span>
        <b>Correo electrónico</b><span>{{ session.user?.email || '—' }}</span>
      </div>

      <div class="profile-actions">
        <RouterLink class="btn btn-navy" :to="{ name: 'profile-edit' }">
          Editar perfil
        </RouterLink>
        <RouterLink class="btn btn-outline" :to="{ name: 'password-change' }">
          Cambiar contraseña
        </RouterLink>
      </div>
    </section>
  </main>
</template>
