<script setup>
import { computed } from 'vue'

const props = defineProps({
  cityName: { type: String, required: true },
  forecast: { type: Object, required: true },
  // Placa 1: días 1 y 2. Placa 2: días 3 y 4. Sin valor se muestran los cuatro.
  plate: { type: Number, default: null },
})

const mainDays = computed(() => props.plate === 2 ? [] : props.forecast.days.slice(0, 2))
const outlookDays = computed(() => props.plate === 1 ? [] : props.forecast.days.slice(2, 4))

const dateFormat = new Intl.DateTimeFormat('es-AR', {
  day: '2-digit', month: '2-digit', timeZone: 'UTC',
})

const windArrows = { norte: '↑', noreste: '↗', este: '→', sudeste: '↘', sur: '↓', sudoeste: '↙', oeste: '←', noroeste: '↖' }

function formatDate(date) {
  return dateFormat.format(new Date(date))
}
</script>

<template>
  <article class="forecast-plate" :aria-label="'Pronóstico para ' + cityName">
    <header class="forecast-plate-header">
      <div>
        <h2>{{ cityName }}</h2>
        <p v-if="forecast.updatedAt">Actualizado {{ forecast.updatedAt }}</p>
      </div>
      <div class="forecast-issue">
        <span>Emisión</span>
        <strong>{{ forecast.issuedAt }} HS</strong>
      </div>
    </header>

    <section v-for="(day, index) in mainDays" :key="day.date" class="forecast-day">
      <header class="forecast-day-header" :class="{ 'forecast-next-day': index > 0 }">
        <div>
          <h3>{{ day.label }}</h3>
          <time :datetime="day.date">{{ formatDate(day.date) }}</time>
        </div>
        <dl class="forecast-extremes">
          <div>
            <dt><span class="forecast-thermometer" aria-hidden="true">↓</span> Mín.</dt>
            <dd>{{ day.min }}° <span v-if="day.suburban">{{ day.suburban.min }}°*</span></dd>
          </div>
          <div>
            <dt><span class="forecast-thermometer forecast-thermometer-hot" aria-hidden="true">↑</span> Máx.</dt>
            <dd>{{ day.max }}° <span v-if="day.suburban">{{ day.suburban.max }}°*</span></dd>
          </div>
        </dl>
      </header>
      <ul class="forecast-periods" :class="{ 'forecast-four-periods': day.periods.length === 4 }">
        <li v-for="period in day.periods" :key="period.label" class="forecast-period">
          <h4>{{ period.label }}</h4>
          <span class="forecast-weather-icon" aria-hidden="true">{{ period.icon }}</span>
          <strong>{{ period.temperature }}°</strong>
          <span class="forecast-wind-arrow" aria-hidden="true">{{ windArrows[period.wind.split(' ').at(-1)] }}</span>
          <span class="forecast-wind">Vientos {{ period.wind.toLowerCase() }}</span>
          <span v-if="period.gusts" class="forecast-gusts">Ráfagas de {{ period.gusts }} km/h</span>
          <span class="forecast-sky">{{ period.sky }}</span>
          <span v-if="period.precipitation">Precipitación {{ period.precipitation }}</span>
        </li>
      </ul>
    </section>
    <div v-if="outlookDays.length" class="forecast-outlook" aria-label="Pronóstico de los días 3 y 4">
      <section v-for="(day, index) in outlookDays" :key="day.date" class="forecast-day">
        <header class="forecast-day-header" :class="{ 'forecast-next-day': index === 0 }">
          <div>
            <h3>{{ day.label }}</h3>
            <time :datetime="day.date">{{ formatDate(day.date) }}</time>
          </div>
        </header>
        <div class="forecast-outlook-body">
          <ul class="forecast-periods forecast-outlook-periods">
            <li v-for="period in day.periods" :key="period.label" class="forecast-period">
              <h4>{{ period.label }}</h4>
              <span class="forecast-weather-icon" aria-hidden="true">{{ period.icon }}</span>
              <span v-if="period.precipitation">Precipitación {{ period.precipitation }}</span>
              <span v-if="period.gusts" class="forecast-gusts">Ráfagas de {{ period.gusts }} km/h</span>
            </li>
          </ul>
          <dl class="forecast-outlook-extremes">
            <div><dt>Mín.</dt><dd>{{ day.min }}° <span v-if="day.suburban">{{ day.suburban.min }}°*</span></dd></div>
            <div><dt>Máx.</dt><dd>{{ day.max }}° <span v-if="day.suburban">{{ day.suburban.max }}°*</span></dd></div>
          </dl>
          <dl class="forecast-outlook-sky">
            <template v-for="period in day.periods" :key="period.label">
              <dt>{{ period.label }}</dt><dd>{{ period.sky }}</dd>
            </template>
          </dl>
          <div class="forecast-outlook-wind">
            <span v-for="period in day.periods" :key="period.label" class="forecast-wind-arrow" aria-hidden="true">
              {{ windArrows[period.wind.split(' ').at(-1)] }}
            </span>
            <span>Vientos {{ day.periods.map(period => period.wind.toLowerCase()).join(' y ') }}.</span>
          </div>
        </div>
      </section>
    </div>
    <p v-if="[...mainDays, ...outlookDays].some(day => day.suburban)" class="forecast-note">* Temperatura en zona suburbana</p>
  </article>
</template>
