<script setup>
import { computed } from 'vue'
import ForecastWeatherIcon from './ForecastWeatherIcon.vue'
import ForecastPlateHeader from './ForecastPlateHeader.vue'
import ForecastTemperatures from './ForecastTemperatures.vue'
import './forecastPlate.css'

const props = defineProps({
  cityName: { type: String, required: true },
  forecast: { type: Object, required: true },
  // En la vista previa en vivo se muestran las dos placas juntas.
  plate: { type: Number, default: null },
})

const mainDays = computed(() => props.plate === 2 ? [] : props.forecast.days.slice(0, 2))
const outlookDays = computed(() => props.plate === 1 ? [] : props.forecast.days.slice(2, 4))
const dateFormat = new Intl.DateTimeFormat('es-AR', {
  day: '2-digit', month: 'short', year: '2-digit', timeZone: 'UTC',
})

// La dirección indica de dónde viene el viento. La flecha apunta hacia dónde se desplaza.
const windAngles = { norte: 0, noreste: 45, este: 90, sudeste: 135, sur: 180, sudoeste: 225, oeste: 270, noroeste: 315 }

// Una placa sigue vigente varios días. El encabezado no cambia al pasar la medianoche.
function weekday(day) {
  return day.label.split(' — ').at(-1)
}

function formatDate(date) {
  return dateFormat.formatToParts(new Date(date))
    .filter(part => part.type !== 'literal')
    .map(part => part.value.replace('.', '').toUpperCase())
    .join('/')
}

function skyText(period) {
  if (!period.condition) return '—'
  if (!period.precipitation) return period.sky
  // Evita que el porcentaje se corte entre dos líneas en los tramos angostos.
  const probability = period.precipitation.replaceAll(' ', '\u00a0')
  if (/lluvias|lloviznas|tormentas/.test(period.condition)) {
    return `${probability} prob. de ${period.condition}`
  }
  return `${period.sky}, precipitación ${probability}`
}

function windText(period) {
  return period.gusts ? `Ráfagas: ${period.gusts} km/h` : period.wind || '—'
}

function outlookSky([first, last]) {
  const morning = skyText(first)
  const evening = skyText(last)
  if (morning === evening) return morning === '—' ? morning : morning + '.'
  return `${morning} de madrugada y mañana. ${evening} de tarde y noche.`
}

function outlookWind([first, last]) {
  if (!first.wind && !last.wind) return '—'
  let text = `Vientos ${first.wind.toLowerCase() || '—'}`
  if (first.direction === last.direction && first.intensity && last.intensity && first.intensity !== last.intensity) {
    text = `Vientos ${first.intensity} a ${last.wind.toLowerCase()}`
  } else if (first.intensity === last.intensity && first.direction && last.direction && first.direction !== last.direction) {
    text += ` rotando al ${last.direction}`
  } else if (first.wind !== last.wind) {
    text += ` rotando a ${last.wind.toLowerCase() || '—'}`
  }
  if (first.gusts && first.gusts === last.gusts) return `${text}. Ráfagas de ${first.gusts} km/h.`
  if (first.gusts && last.gusts) return `${text}. Ráfagas de ${first.gusts} y ${last.gusts} km/h, respectivamente.`
  if (first.gusts) text += `. Ráfagas de ${first.gusts} km/h por la madrugada y mañana`
  if (last.gusts) text += `. Ráfagas de ${last.gusts} km/h por la tarde y noche`
  return text + '.'
}
</script>

<template>
  <div class="forecast-plate">
    <article v-if="mainDays.length" class="plate-sheet plate-daily" :aria-label="'Pronóstico meteorológico para ' + cityName">
      <ForecastPlateHeader :city-name="cityName" />
      <div class="forecast-issue">
        <time :datetime="mainDays[0].date">{{ formatDate(mainDays[0].date) }}</time>
        <span>Hora de<br />emisión</span>
        <strong>{{ forecast.issuedAt ? forecast.issuedAt + ' HS' : '—' }}</strong>
      </div>
      <section v-for="day in mainDays" :key="day.date" class="forecast-daily"
        :style="{ '--period-count': day.periods.length }">
        <h3 :class="{ 'plate-long-day': weekday(day) === 'Miércoles' }">{{ weekday(day) }}</h3>
        <ForecastTemperatures :day="day" title />
        <div class="plate-periods">
          <div v-for="period in day.periods" :key="period.period" class="plate-period">
            <h4>{{ period.label }}</h4>
            <ForecastWeatherIcon :condition="period.condition" :period="period.period" :gusts="Boolean(period.gusts)" />
            <div class="plate-reading">
              <template v-if="period.temperature !== '' && period.temperature != null">{{ period.temperature }}<span>°C</span></template>
              <template v-else>—</template>
            </div>
          </div>
        </div>
        <div class="plate-winds">
          <strong>Vientos</strong>
          <span v-for="period in day.periods" :key="period.period" :title="period.wind"
            :aria-label="[period.label, period.wind, period.gusts && windText(period)].filter(Boolean).join(', ')">
            {{ windText(period) }}
          </span>
        </div>
        <div class="plate-sky">
          <strong>Tiempo</strong>
          <span v-for="period in day.periods" :key="period.period" :class="{ 'plate-probability': period.precipitation }"
            :aria-label="period.label + ', ' + skyText(period)">{{ skyText(period) }}</span>
        </div>
      </section>
      <div v-if="mainDays.some(day => day.suburban)" class="plate-note">* Temperatura en zona suburbana</div>
    </article>

    <article v-if="outlookDays.length" class="plate-sheet plate-extended" :aria-label="'Pronóstico extendido para ' + cityName">
      <ForecastPlateHeader :city-name="cityName" extended />
      <div class="forecast-outlook">
        <section v-for="day in outlookDays" :key="day.date" class="plate-outlook-day">
          <h3 :class="{ 'plate-long-day': weekday(day) === 'Miércoles' }">{{ weekday(day) }}</h3>
          <time :datetime="day.date">{{ formatDate(day.date) }}</time>
          <div class="plate-periods">
            <div v-for="period in day.periods" :key="period.period" class="plate-period">
              <h4>{{ period.label.replace(' / ', '/') }}</h4>
              <ForecastWeatherIcon :condition="period.condition" :period="period.period" :gusts="Boolean(period.gusts)" />
            </div>
          </div>
          <ForecastTemperatures :day="day" />
          <div class="plate-outlook-sky" :class="{ 'plate-long-text': outlookSky(day.periods).length > 95 }">
            {{ outlookSky(day.periods) }}
          </div>
          <div class="plate-arrows" aria-hidden="true">
            <svg v-for="period in day.periods" :key="period.period" viewBox="0 0 64 64">
              <path v-if="period.direction" d="M20 5H44V35H58L32 62 6 35H20Z" fill="currentColor"
                :transform="`rotate(${windAngles[period.direction]} 32 32)`" />
            </svg>
          </div>
          <div class="plate-outlook-wind" :class="{ 'plate-long-text': outlookWind(day.periods).length > 95 }">
            {{ outlookWind(day.periods) }}
          </div>
        </section>
      </div>
      <div v-if="outlookDays.some(day => day.suburban)" class="plate-note">* Temperatura en zona suburbana</div>
    </article>
  </div>
</template>
