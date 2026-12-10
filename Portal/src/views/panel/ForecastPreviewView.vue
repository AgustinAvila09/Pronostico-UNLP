<script setup>
import { useRoute } from 'vue-router'

const route = useRoute()
</script>

<template>
  <section>
    <h1>Previsualización del pronóstico {{ route.params.id }}</h1>
  </section>
</template>
