<script setup>
import { computed } from 'vue'

const props = defineProps({
  condition: { type: String, default: '' },
  period: { type: String, required: true },
  gusts: Boolean,
})

// Símbolos de tifon61/Pronostico-unlp (images), distribuidos localmente con el portal.
const symbols = import.meta.glob('../assets/forecast/weather/*.png', { eager: true, import: 'default' })
const templates = {
  despejado: 'Despejado',
  'ligeramente nublado': 'Ligeramente_nublado',
  'algo nublado': 'Algo_nublado',
  'parcialmente nublado': 'Parcialmente_nublado',
  cubierto: 'Cubierto',
  neblinas: 'Neblina',
  nieblas: 'Nieblas',
  lluvias: 'Lluvia',
  'lluvias aisladas': 'Lluvia',
  lloviznas: 'Lloviznas',
  'lluvias y tormentas': 'Tormentas',
  'lluvias y tormentas aisladas': 'Tormentas',
  'tormentas aisladas': 'Tormentas',
}
const windy = { Lluvia: 'Lluvias', Tormentas: 'Lluvias_tormentas' }
const icon = computed(() => {
  const base = templates[props.condition]
  if (!base) return null
  const light = ['noche', 'madrugada', 'tarde_noche'].includes(props.period) ? 'noche' : 'dia'
  const path = '../assets/forecast/weather/'
  if (base === 'Neblina') return symbols[path + 'Neblina.png']
  const windIcon = symbols[`${path}${windy[base] ?? base}_${light}_viento.png`]
  return (props.gusts && windIcon) || symbols[`${path}${base}_${light}.png`]
})
</script>

<template>
  <img v-if="icon" class="forecast-weather-symbol" :src="icon" alt="" :data-condition="condition" />
  <span v-else class="forecast-weather-symbol" aria-hidden="true">—</span>
</template>
