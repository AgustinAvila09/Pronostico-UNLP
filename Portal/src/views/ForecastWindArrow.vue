<script setup>
defineProps({ direction: { type: String, required: true } })
// La dirección indica de dónde viene el viento. La flecha apunta hacia donde sopla.
const angles = { norte: 180, noreste: 225, este: 270, sudeste: 315, sur: 0, sudoeste: 45, oeste: 90, noroeste: 135 }
</script>

<template>
  <svg class="plate-arrow" viewBox="0 0 100 100" role="img" :aria-label="'Viento del ' + direction">
    <title>Viento del {{ direction }}</title>
    <path d="M35 72h30V42h17L50 12 18 42h17Z" fill="currentColor" :transform="`rotate(${angles[direction]} 50 50)`" />
  </svg>
</template>
