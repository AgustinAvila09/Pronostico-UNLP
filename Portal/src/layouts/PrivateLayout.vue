<script setup>
import { useNewsMocks } from '../newsApi.js'

const showNews = import.meta.env.DEV && useNewsMocks
</script>

<template>
  <div>
    <header>
      <RouterLink :to="{ name: 'forecasts' }">Pronósticos</RouterLink>
      <RouterLink v-if="showNews" :to="{ name: 'panel-news' }">Noticias</RouterLink>
      <RouterLink :to="{ name: 'profile' }">Perfil</RouterLink>
    </header>
    <RouterView v-slot="{ Component, route }">
      <component :is="Component" :key="route.name === 'panel-news-edit' ? route.path : undefined" />
    </RouterView>
  </div>
</template>
