<script setup>
import { useSessionStore } from '../../stores/session'

const session = useSessionStore()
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
