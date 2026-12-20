<script setup>
defineProps({ day: { type: Object, required: true }, title: Boolean })
</script>

<template>
  <div class="plate-temperatures" :class="{ 'plate-split': day.suburban }">
    <div v-if="title" class="plate-temperature-title">Temperatura</div>
    <dl>
      <div v-for="key in ['min', 'max']" :key="key">
        <dt :aria-label="key === 'min' ? 'Mínima' : 'Máxima'">{{ key }}</dt>
        <dd>
          <svg viewBox="0 0 22 70" :class="{ 'plate-hot': key === 'max' }" aria-hidden="true">
            <path d="M7 51V6a4 4 0 0 1 8 0v45a9.5 9.5 0 1 1-8 0ZM15 15h5m-5 10h5m-5 10h5m-5 10h5"
              stroke="currentColor" stroke-width="1.6" fill="none" />
            <circle cx="11" cy="60" r="7" fill="currentColor" />
            <path d="M11 60V31" stroke="currentColor" stroke-width="4" />
          </svg>
          <div>
            <span v-for="(values, index) in (day.suburban ? [day, day.suburban] : [day])" :key="index"
              :class="{ 'plate-long-value': String(values[key]).length > 3 }">
              <template v-if="values[key] !== '' && values[key] != null">{{ values[key] }}<small>°C</small></template>
              <template v-else>—</template>{{ index ? '*' : '' }}
            </span>
          </div>
        </dd>
      </div>
    </dl>
  </div>
</template>
