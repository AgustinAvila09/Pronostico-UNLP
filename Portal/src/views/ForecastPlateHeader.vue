<script setup>
defineProps({
  cityName: { type: String, required: true },
  forecast: { type: Object, required: true },
  extended: Boolean,
})
</script>

<template>
  <header class="forecast-plate-header">
    <div>
      <h2>{{ cityName }}</h2>
      <span v-if="extended">Pronóstico extendido</span>
      <span v-else-if="forecast.updatedAt">Actualizado {{ forecast.updatedAt }}</span>
    </div>
    <div v-if="forecast.issuedAt" class="forecast-issue">
      Emisión <strong>{{ forecast.issuedAt }} hs</strong>
    </div>
  </header>
</template>
