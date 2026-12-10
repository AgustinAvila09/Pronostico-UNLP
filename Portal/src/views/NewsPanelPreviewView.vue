<script setup>
import { useRouter } from 'vue-router'
import { useSessionStore } from '../stores/session.js'

const router = useRouter()
const session = useSessionStore()

function enter(isAdmin) {
  if (!session.isAuthenticated || session.user.newsDemo === true) {
    session.setUser({ name: isAdmin ? 'Administrador de prueba' : 'Pronosticador de prueba', isAdmin, newsDemo: true })
  }
  router.push({ name: 'panel-news' })
}
</script>

<template>
  <main class="news-page">
    <h1>Prueba del panel de noticias</h1>
    <p>Usá una sesión simulada de desarrollo para recorrer el listado y el formulario.</p>
    <RouterLink :to="{ name: 'news' }">Noticias públicas</RouterLink>
    <div class="news-demo-actions">
      <button class="news-back" type="button" @click="enter(false)">Entrar como pronosticador</button>
      <button class="news-back" type="button" @click="enter(true)">Entrar como administrador</button>
    </div>
  </main>
</template>
