<template>
  <RouterView v-slot="{ Component, route }">
    <component :is="Component" :key="route.name === 'news-form-demo' ? route.path : undefined" />
  </RouterView>
</template>
