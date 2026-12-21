<script setup>
defineProps({ day: { type: Object, required: true } })

function format(value) {
  return value == null || value === '' ? '—' : value + '°'
}
</script>

<template>
  <dl class="plate-temperatures">
    <div v-for="key of ['min', 'max']" :key="key" class="plate-extreme">
      <dt>{{ key === 'min' ? 'Mín' : 'Máx' }}</dt>
      <dd>
        <svg viewBox="0 0 30 90" aria-hidden="true" :fill="key === 'min' ? '#00bcd4' : '#ef4444'">
          <path d="M9 55V12a7 7 0 0 1 14 0v43a13.5 13.5 0 1 1-14 0Z" fill="none" stroke="white" stroke-width="3" />
          <circle cx="16" cy="67" r="10" />
          <path :d="key === 'min' ? 'M16 28V67' : 'M16 17V67'" stroke-width="6" stroke-linecap="round"
            :stroke="key === 'min' ? '#00bcd4' : '#ef4444'" />
        </svg>
        <span :title="day.suburban ? 'Temperatura urbana' : 'Temperatura'">{{ format(day[key]) }}</span>
        <small v-if="day.suburban" title="Temperatura suburbana">{{ format(day.suburban[key]) }}*</small>
      </dd>
    </div>
  </dl>
</template>
