<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useSessionStore } from '../stores/session'

const router = useRouter()
const session = useSessionStore()
const logoutConfirmationOpen = ref(false)
const userMenuOpen = ref(false)

async function logout() {
  const loggedOut = await session.logout()
  if (loggedOut) {
    await router.replace({ name: 'home' })
  }
}

function openLogoutConfirmation() {
  closeUserMenu()
  logoutConfirmationOpen.value = true
}

function closeLogoutConfirmation() {
  if (!session.loading) logoutConfirmationOpen.value = false
}

function closeUserMenu() {
  userMenuOpen.value = false
}

function toggleUserMenu() {
  userMenuOpen.value = !userMenuOpen.value
}
</script>

<template>
  <div class="private-shell">
    <header class="side private-header">
      <RouterLink class="admin-brand" :to="{ name: 'forecasts' }">
        <img src="../assets/forecast/fcag.png" alt="" />
        <img src="../assets/forecast/group.png" alt="" />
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

      <div class="user-menu">
        <button
          class="user-menu-button"
          type="button"
          :aria-label="`Abrir menú de ${session.fullName || session.user?.email}`"
          :aria-expanded="userMenuOpen"
          @click="toggleUserMenu"
        >
          <span class="user-avatar" aria-hidden="true">{{ session.initials }}</span>
        </button>
        <div v-if="userMenuOpen" class="user-dropdown">
          <span class="role">{{ session.roleLabel }}</span>
          <RouterLink
            class="user-profile-link"
            :to="{ name: 'profile' }"
            @click="closeUserMenu"
          >
            Perfil
          </RouterLink>
          <button type="button" :disabled="session.loading" @click="openLogoutConfirmation">
            {{ session.loading ? 'Cerrando sesión…' : 'Cerrar sesión' }}
          </button>
        </div>
      </div>
    </header>

    <main class="private-content">
      <p v-if="session.error" class="private-error" role="alert">{{ session.error }}</p>
      <div
        v-if="session.requiresPasswordChange"
        class="private-password-error"
        role="alert"
      >
        <p>Tenés que cambiar la contraseña temporal antes de continuar.</p>
        <RouterLink :to="{ name: 'password-change' }">Cambiar contraseña</RouterLink>
      </div>
      <RouterView v-slot="{ Component, route }">
        <component :is="Component" :key="route.name === 'panel-news-edit' ? route.path : undefined" />
      </RouterView>
    </main>

    <div v-if="logoutConfirmationOpen" class="forecast-dialog-backdrop">
      <section
        class="forecast-delete-dialog logout-dialog"
        role="alertdialog"
        aria-modal="true"
        aria-labelledby="logout-title"
        aria-describedby="logout-description"
      >
        <h2 id="logout-title">🚪 Cerrar sesión</h2>
        <p id="logout-description">
          ¿Confirma la acción? Se cerrará su sesión actual y deberá iniciar sesión nuevamente
          para acceder al panel.
        </p>
        <div class="forecast-dialog-actions">
          <button
            class="forecast-action"
            type="button"
            :disabled="session.loading"
            @click="closeLogoutConfirmation"
          >
            Cancelar
          </button>
          <button
            class="forecast-action forecast-action-danger"
            type="button"
            :disabled="session.loading"
            @click="logout"
          >
            {{ session.loading ? 'Cerrando…' : 'Confirmar' }}
          </button>
        </div>
      </section>
    </div>
  </div>
</template>
