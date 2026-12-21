<script setup>
import { computed } from 'vue'
import ForecastWeatherIcon from './ForecastWeatherIcon.vue'
import ForecastPlateHeader from './ForecastPlateHeader.vue'
import ForecastTemperatures from './ForecastTemperatures.vue'
import ForecastWindArrow from './ForecastWindArrow.vue'
import './forecastPlate.css'

const props = defineProps({
  cityName: { type: String, required: true },
  forecast: { type: Object, required: true },
  plate: { type: Number, default: null },
  activeDay: { type: Number, default: null },
})

// En el inicio se ven los cuatro días, en la carga el día activo y en cada JPG dos días.
const days = computed(() => props.forecast.days.filter(({ number }) =>
  (!props.plate || Math.ceil(number / 2) === props.plate) &&
  (!props.activeDay || number === props.activeDay)
))

function shortDate(date) {
  return date.slice(5).split('-').reverse().join('/')
}

function hasRainChance(period) {
  return period.precipitation && period.probability !== '0'
}

function sky(period) {
  return hasRainChance(period)
    ? `${period.precipitation} prob. ${period.condition}`
    : period.sky || '—'
}

function windSummary([first, last]) {
  if (!first.wind && !last.wind) return '—'
  let text = (first.wind || last.wind).toLowerCase()
  if (first.wind && last.wind && first.wind !== last.wind) {
    if (first.direction === last.direction) text = `${first.intensity} a ${last.wind.toLowerCase()}`
    else if (first.intensity === last.intensity) text += ` rotando al ${last.direction}`
    else text += ` rotando a ${last.wind.toLowerCase()}`
  }
  return `Vientos ${text}.`
}

function gustSummary([first, last]) {
  if (first.gusts && last.gusts) {
    return first.gusts === last.gusts
      ? `Ráfagas de ${first.gusts} km/h.`
      : `Ráfagas de ${first.gusts} y ${last.gusts} km/h, respectivamente.`
  }
  if (first.gusts) return `Ráfagas de ${first.gusts} km/h de madrugada y mañana.`
  if (last.gusts) return `Ráfagas de ${last.gusts} km/h de tarde y noche.`
  return ''
}
</script>

<template>
  <div class="forecast-plate" :class="{ 'plate-print': plate, 'plate-single': activeDay }">
    <ForecastPlateHeader :city-name="cityName" :forecast="forecast" :extended="plate === 2" />
    <p v-if="forecast.outdated" class="plate-stale">El último pronóstico disponible corresponde a una emisión anterior.</p>
    <section v-for="day in days" :key="day.date" class="plate-day"
      :class="{ 'plate-extended': day.number > 2, 'plate-light': [2, 3].includes(day.number) }"
      :style="{ '--day-index': day.number - 1, '--period-count': day.periods.length }">
      <header class="plate-day-header">
        <div>
          <h3>{{ day.number > 2 ? day.label.split(' — ').at(-1) : day.label }}</h3>
          <time :datetime="day.date">{{ shortDate(day.date) }}</time>
        </div>
        <ForecastTemperatures v-if="day.number <= 2" :day="day" />
      </header>
      <div class="plate-day-body">
        <div class="plate-periods">
          <div v-for="period in day.periods" :key="period.period" class="plate-period">
            <h4>{{ period.label }}</h4>
            <ForecastWeatherIcon :condition="period.condition" :period="period.period" :gusts="Boolean(period.gusts)" />
            <template v-if="day.number <= 2">
              <div class="plate-reading" :class="{ 'plate-night': ['madrugada', 'noche'].includes(period.period) }">
                {{ period.temperature === '' || period.temperature == null ? '—' : period.temperature + '°' }}
              </div>
              <div class="plate-wind" :title="period.wind">
                <span><ForecastWindArrow v-if="period.direction" :direction="period.direction" /></span>
                {{ period.intensity || '—' }}
              </div>
            </template>
            <div v-if="hasRainChance(period)" class="plate-rain" :data-probability="period.probability">
              <span aria-hidden="true">💧</span> {{ period.precipitation }} prob.
            </div>
            <div v-if="period.gusts" class="plate-gust"><span aria-hidden="true">💨</span> Ráf. {{ period.gusts }} km/h</div>
            <div v-if="day.number <= 2" class="plate-sky">{{ period.sky || '—' }}</div>
          </div>
        </div>
        <template v-if="day.number > 2">
          <ForecastTemperatures :day="day" />
          <div class="plate-description">
            <template v-if="sky(day.periods[0]) === sky(day.periods[1])">{{ sky(day.periods[0]) }}</template>
            <template v-else>
              <div v-for="period in day.periods" :key="period.period">
                <strong>{{ period.label }}</strong>{{ sky(period) }}
              </div>
            </template>
          </div>
          <div class="plate-outlook-wind">
            <ForecastWindArrow v-for="direction in new Set(day.periods.map(p => p.direction).filter(Boolean))"
              :key="direction" :direction="direction" />
            <div>{{ windSummary(day.periods) }} <u>{{ gustSummary(day.periods) }}</u></div>
          </div>
        </template>
      </div>
    </section>
    <div v-if="days.some(day => day.suburban)" class="plate-note">* Temperatura en zona suburbana</div>
    <div v-if="plate" class="plate-signature">
      <img src="../assets/forecast/unlp.png" alt="UNLP" />
      <img src="../assets/forecast/fcag.png" alt="FCAG" />
      <img src="../assets/forecast/group.png" alt="" />
      Grupo de Pronóstico de la UNLP
    </div>
  </div>
</template>
