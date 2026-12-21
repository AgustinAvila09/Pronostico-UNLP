<template>
  <header class="portal-header">
    <RouterLink class="portal-brand" :to="{ name: 'home' }">
      <img src="../assets/forecast/fcag.png" alt="" />
      <img src="../assets/forecast/group.png" alt="" />
      Grupo de Pronóstico de la UNLP
    </RouterLink>
    <nav aria-label="Navegación pública">
      <RouterLink :to="{ name: 'home' }">Pronósticos</RouterLink>
      <RouterLink
        class="portal-news-link"
        :to="{ name: 'news' }"
        :aria-current="$route.name === 'news-detail' ? 'location' : $route.name === 'news' ? 'page' : undefined"
      >Noticias</RouterLink>
      <RouterLink :to="{ name: 'institutional' }">Institucional</RouterLink>
      <RouterLink class="portal-login-link" :to="{ name: 'login' }" aria-label="Iniciar sesión" title="Iniciar sesión">
        <span class="portal-login-icon" aria-hidden="true"></span>
      </RouterLink>
    </nav>
  </header>
</template>
