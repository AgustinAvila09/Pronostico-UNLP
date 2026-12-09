<template>
  <main>
    <header>
      <RouterLink :to="{ name: 'forecasts' }">Pronósticos</RouterLink>
      <RouterLink :to="{ name: 'profile' }">Perfil</RouterLink>
    </header>
    <RouterView />
  </main>
</template>
