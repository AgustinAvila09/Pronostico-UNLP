<template>
  <header class="portal-header">
    <RouterLink class="portal-brand" :to="{ name: 'home' }">Grupo de Pronóstico de la UNLP</RouterLink>
    <nav aria-label="Navegación pública">
      <RouterLink :to="{ name: 'home' }">Pronósticos</RouterLink>
      <RouterLink
        class="portal-news-link"
        :to="{ name: 'news' }"
        :aria-current="$route.name === 'news-detail' ? 'location' : undefined"
      >Noticias</RouterLink>
    </nav>
  </header>
</template>
