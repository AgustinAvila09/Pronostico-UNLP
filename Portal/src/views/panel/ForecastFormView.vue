<script setup>
import { useRoute } from 'vue-router'

const route = useRoute()
</script>

<template>
  <section>
    <h1>{{ route.params.id ? 'Editar pronóstico' : 'Cargar pronóstico' }}</h1>
  </section>
</template>
