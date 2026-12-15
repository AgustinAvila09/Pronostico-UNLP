<script setup>
import { useRouter } from 'vue-router'
import { useSessionStore } from '../stores/session'

const router = useRouter()
const session = useSessionStore()

async function logout() {
  const loggedOut = await session.logout()
  if (loggedOut) {
    await router.replace({ name: 'login' })
  }
}
</script>

<template>
  <div class="private-shell">
    <header class="side private-header">
      <RouterLink class="admin-brand" :to="{ name: 'forecasts' }">
        <span class="logo-b" aria-hidden="true">✳</span>
        <span class="admin-brand-label">Grupo de Pronóstico de la UNLP</span>
      </RouterLink>

      <nav class="admin-links" aria-label="Navegación principal">
        <RouterLink :to="{ name: 'forecasts' }">Pronósticos</RouterLink>
        <RouterLink :to="{ name: 'panel-news' }">Noticias</RouterLink>
        <RouterLink :to="{ name: 'admin-institutional' }">Institucional</RouterLink>
        <RouterLink v-if="session.isAdmin" :to="{ name: 'admin-forecasters' }">
          Pronosticadores
        </RouterLink>
        <RouterLink v-if="session.isAdmin" :to="{ name: 'admin-cities' }">
          Ciudades
        </RouterLink>
      </nav>

      <details class="user-menu">
        <summary :aria-label="`Abrir menú de ${session.fullName || session.user?.email}`">
          <span class="user-avatar" aria-hidden="true">{{ session.initials }}</span>
        </summary>
        <div class="user-dropdown">
          <span class="role">{{ session.roleLabel }}</span>
          <RouterLink :to="{ name: 'profile' }">Perfil</RouterLink>
          <button type="button" :disabled="session.loading" @click="logout">
            {{ session.loading ? 'Cerrando sesión…' : 'Cerrar sesión' }}
          </button>
        </div>
      </details>
    </header>

    <main class="private-content">
      <p v-if="session.error" class="private-error" role="alert">{{ session.error }}</p>
      <RouterView v-slot="{ Component, route }">
        <component :is="Component" :key="route.name === 'panel-news-edit' ? route.path : undefined" />
      </RouterView>
    </main>
  </div>
</template>
