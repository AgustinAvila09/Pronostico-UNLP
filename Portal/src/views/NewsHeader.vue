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
      <RouterLink :to="{ name: 'home', hash: '#institucional' }">Institucional</RouterLink>
      <RouterLink class="portal-login-link" :to="{ name: 'login' }" aria-label="Iniciar sesión" title="Iniciar sesión">
        <span class="portal-login-icon" aria-hidden="true"></span>
      </RouterLink>
    </nav>
  </header>
</template>
