<script setup>
defineProps({
  cityName: { type: String, required: true },
  extended: Boolean,
})
</script>

<template>
  <header class="forecast-plate-header">
    <div class="forecast-plate-title">{{ extended ? 'Pronóstico extendido' : 'Pronóstico meteorológico' }}</div>
    <img class="plate-faculty" src="../assets/forecast/fcag.png" alt="Facultad de Ciencias Astronómicas y Geofísicas" />
    <img class="plate-group" src="../assets/forecast/group.png" alt="Grupo de Pronóstico" />
    <h2 :style="{ fontSize: Math.min(cityName.length > 10 ? 5 : 6.6, 65 / cityName.length) + 'cqi' }">{{ cityName }}</h2>
    <img class="plate-university" src="../assets/forecast/unlp.png" alt="Universidad Nacional de La Plata" />
  </header>
</template>
