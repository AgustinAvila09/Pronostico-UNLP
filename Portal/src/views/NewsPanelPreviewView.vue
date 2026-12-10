<script setup>
import { useRouter } from 'vue-router'
import { useSessionStore } from '../stores/session.js'

const router = useRouter()
const session = useSessionStore()

function enter() {
  if (!session.isAuthenticated) {
    session.setUser({ name: 'Pronosticador de prueba', isAdmin: false })
  }
  router.push({ name: 'panel-news' })
}
</script>

<template>
  <main class="news-page">
    <h1>Prueba del panel de noticias</h1>
    <p>Usá una sesión simulada de desarrollo para recorrer el listado y el formulario.</p>
    <button class="news-back" type="button" @click="enter">Entrar al panel de prueba</button>
  </main>
</template>
