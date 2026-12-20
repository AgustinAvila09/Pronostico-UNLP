<script setup>
import { computed } from 'vue'

const props = defineProps({
  condition: { type: String, default: '' },
  period: { type: String, required: true },
  gusts: Boolean,
})

// El tramo elige la luz y el fenómeno determina las capas del dibujo.
const templates = {
  despejado: { clear: true },
  'ligeramente nublado': { clear: true, cloud: 'small' },
  'algo nublado': { clear: true, cloud: 'single' },
  'parcialmente nublado': { clear: true, cloud: 'double' },
  cubierto: { cloud: 'double' },
  neblinas: { fog: 2, cloud: 'single' },
  nieblas: { fog: 4, cloud: 'double' },
  lluvias: { rain: 'drops', cloud: 'single' },
  'lluvias aisladas': { rain: 'lines', cloud: 'double', clear: true },
  lloviznas: { rain: 'fine', cloud: 'single' },
  'lluvias y tormentas': { rain: 'lines', cloud: 'double', lightning: true },
  'lluvias y tormentas aisladas': { rain: 'lines', cloud: 'double', lightning: true },
  'tormentas aisladas': { cloud: 'double', lightning: true },
}

const icon = computed(() => templates[props.condition])
const night = computed(() => ['madrugada', 'noche', 'tarde_noche'].includes(props.period))
const raised = computed(() => icon.value.rain || icon.value.lightning || icon.value.fog)
const foreground = computed(() => {
  if (icon.value.cloud === 'small') return 'translate(17 77) scale(.72)'
  if (icon.value.cloud === 'single' && !icon.value.clear) return 'translate(16 27)'
  if (icon.value.lightning) return 'translate(15 41) scale(.82)'
  return raised.value ? 'translate(7 37) scale(.91)' : 'translate(7 57) scale(.91)'
})
// Las dos filas de precipitación se centran debajo de la nube. El rayo ocupa el centro.
const rainRows = computed(() => {
  if (!icon.value.lightning) return [[36, 66, 96, 126, 156], [50, 80, 110, 140]]
  if (props.condition === 'lluvias y tormentas aisladas') return [[38, 61, 118, 141], [50, 129]]
  return [[30, 53, 76, 120, 143], [42, 65, 129]]
})
const cloud = 'M30 96a29 29 0 0 1 2-58A38 38 0 0 1 105 22a29 29 0 0 1 32 14 30 30 0 0 1 2 60Z'
const star = 'M0-15 4-5 15-5 6 2 9 13 0 7-9 13-6 2-15-5-4-5Z'
</script>

<template>
  <svg v-if="icon" class="forecast-weather-symbol" viewBox="0 0 200 170" aria-hidden="true"
    :data-condition="condition" :data-light="night ? 'night' : 'day'">
    <g :transform="raised ? 'translate(0 -5)' : undefined">
      <path v-if="icon.cloud === 'double'" :d="cloud" :transform="raised ? 'translate(39 22) scale(.92)' : 'translate(39 42) scale(.92)'"
        :fill="night ? '#2b607e' : '#819fbc'" />
      <g v-if="icon.clear" :transform="icon.cloud ? (raised ? 'translate(0 -12)' : undefined) : 'translate(-60 -11) scale(1.25)'">
        <g v-if="night" fill="#ffc400" stroke="#ffc400" stroke-width="4" stroke-linejoin="round">
          <path d="M143 25a54 54 0 1 1-59 88 64 64 0 0 0 59-88Z" />
          <path :d="star" transform="translate(114 57) scale(.9)" />
          <path :d="star" transform="translate(124 29) scale(.48)" />
          <path :d="star" transform="translate(92 43) scale(.3)" />
        </g>
        <g v-else :transform="icon.cloud === 'single' || icon.cloud === 'small' ? 'translate(-13 -11) scale(1.1)' : undefined">
          <circle cx="128" cy="77" r="29" fill="#ffcf00" />
          <path v-for="ray in 8" :key="ray" d="M128 27v11" :transform="`rotate(${ray * 45} 128 77)`"
            stroke="#ffcf00" stroke-linecap="round" stroke-width="7" />
        </g>
      </g>
      <g v-if="icon.rain" fill="#ade3fc" stroke="#ade3fc" stroke-linecap="round">
        <g v-for="(row, index) in rainRows" :key="index" :transform="`translate(0 ${index ? 146 : 126})`">
          <g v-for="x in row" :key="x" :transform="`translate(${x} 0)`">
            <path v-if="icon.rain === 'drops'" d="M7 0C7 0-9 15-2 20S11 19 7 0Z" />
            <path v-else d="M6 0 2 13" :stroke-width="icon.rain === 'fine' ? 3 : 6" />
          </g>
        </g>
      </g>
      <path v-if="icon.lightning" d="m103 113-13 23h11l-8 11h-7l-5 21 29-24h-8l11-15h-11l15-16Z" fill="#e7cb28" />
      <path v-if="icon.cloud" :d="cloud" :fill="night ? '#819fbc' : 'white'" :transform="foreground" />
      <g v-if="icon.fog" stroke="#c6e4f0" stroke-width="6" stroke-linecap="round">
        <path v-for="i in icon.fog" :key="i" :d="`M${i % 2 ? 27 : 44} ${129 + i * 10}h115`" />
      </g>
      <path v-if="gusts" :transform="raised ? 'translate(16 71)' : 'translate(10 89)'"
        d="M0 23h47a17 17 0 1 0-17-15M61 23h14a9 9 0 1 0-8-5M34 31h48a12 12 0 1 1-11 7M10 31h12a6 6 0 1 1-6 5"
        fill="none" :stroke="night || !icon.cloud ? 'white' : '#89a4bd'" stroke-width="3.2" stroke-linecap="round" />
    </g>
  </svg>
</template>
