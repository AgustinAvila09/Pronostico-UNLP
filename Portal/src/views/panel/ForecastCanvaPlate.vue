<script setup>
import { computed } from 'vue'
import ForecastWeatherIcon from '../ForecastWeatherIcon.vue'
import ForecastWindArrow from '../ForecastWindArrow.vue'

const props = defineProps({
  cityName: { type: String, required: true },
  forecast: { type: Object, required: true },
  publicationDate: { type: String, required: true },
  plate: { type: Number, required: true },
})

const days = computed(() => props.forecast.days.filter(
  ({ number }) => Math.ceil(number / 2) === props.plate,
))

function dayTitle(day) {
  return day.label.split(' — ').at(-1).toUpperCase()
}

function shortDate(date) {
  return date.slice(5).split('-').reverse().join('/')
}

function temperature(value) {
  return value == null || value === '' ? '—' : `${value}°`
}

function weatherText(period) {
  const condition = period.condition.charAt(0).toUpperCase() + period.condition.slice(1)
  if (period.probability !== '0' && period.precipitation) {
    return `${period.precipitation} prob. de ${period.condition}`
  }
  return condition
}
</script>

<template>
  <article class="canva-plate">
    <header class="canva-plate-header">
      <div class="canva-brand">
        <img src="../../assets/forecast/fcag.png" alt="FCAG">
        <span>Facultad de Ciencias Astronómicas y Geofísicas</span>
      </div>
      <div class="canva-title">
        <img src="../../assets/forecast/group.png" alt="">
        <div>
          <strong>Pronóstico meteorológico</strong>
          <span>Grupo de Pronóstico</span>
        </div>
      </div>
      <div class="canva-city">{{ cityName }}</div>
      <img class="canva-unlp" src="../../assets/forecast/unlp.png" alt="UNLP">
    </header>

    <div class="canva-issue">
      <div>
        <span>Fecha de emisión</span>
        <strong>{{ publicationDate }}</strong>
      </div>
      <div>
        <span>Hora de emisión</span>
        <strong>{{ forecast.issuedAt }} hs</strong>
      </div>
    </div>

    <section
      v-for="day in days"
      :key="day.date"
      class="canva-day"
      :class="{ 'canva-day-light': day.number % 2 === 0 }"
      :style="{ '--period-count': day.periods.length }"
    >
      <header class="canva-day-header">
        <div>
          <h2>{{ dayTitle(day) }}</h2>
          <time :datetime="day.date">{{ shortDate(day.date) }}</time>
        </div>
        <div class="canva-period-labels">
          <span v-for="period in day.periods" :key="period.period">{{ period.label }}</span>
        </div>
      </header>

      <div class="canva-day-body">
        <div class="canva-temperatures">
          <span>Temperatura</span>
          <dl>
            <div>
              <dt>Mín</dt>
              <dd>
                <strong>{{ temperature(day.min) }}</strong>
                <small v-if="day.suburban">{{ temperature(day.suburban.min) }}*</small>
              </dd>
            </div>
            <div>
              <dt>Máx</dt>
              <dd>
                <strong>{{ temperature(day.max) }}</strong>
                <small v-if="day.suburban">{{ temperature(day.suburban.max) }}*</small>
              </dd>
            </div>
          </dl>
        </div>

        <div class="canva-period-grid">
          <div
            v-for="period in day.periods"
            :key="period.period"
            class="canva-period"
            :class="{ 'canva-period-with-temperature': day.number <= 2 }"
          >
            <ForecastWeatherIcon
              :condition="period.condition"
              :period="period.period"
              :gusts="Boolean(period.gusts)"
            />
            <strong v-if="day.number <= 2" class="canva-period-temperature">
              {{ temperature(period.temperature) }}
            </strong>
            <div class="canva-wind">
              <ForecastWindArrow v-if="period.direction" :direction="period.direction" />
              <span>{{ period.wind || '—' }}</span>
            </div>
            <div class="canva-weather">
              <span>{{ weatherText(period) }}</span>
              <small v-if="period.gusts">Ráfagas de {{ period.gusts }} km/h</small>
            </div>
          </div>
        </div>
      </div>
    </section>
  </article>
</template>

<style scoped>
.canva-plate {
  width: 800px;
  height: 1200px;
  overflow: hidden;
  display: grid;
  grid-template-rows: 150px 76px 1fr 1fr;
  box-sizing: border-box;
  background: #e8f3fb;
  color: #153b5b;
  font-family: 'Portal Inter', Arial, sans-serif;
}

.canva-plate-header {
  display: grid;
  grid-template-columns: 1fr 1.35fr 1fr 72px;
  align-items: center;
  gap: 14px;
  padding: 18px 24px;
  border-bottom: 4px solid #8db4d4;
  color: white;
  background: #153b5b;
}

.canva-brand,
.canva-title {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 0;
}

.canva-brand img {
  width: 72px;
  height: 72px;
  object-fit: contain;
}

.canva-brand span {
  font-size: 10px;
  line-height: 1.25;
}

.canva-title img {
  width: 72px;
  height: 72px;
  object-fit: contain;
}

.canva-title div {
  display: grid;
  gap: 3px;
}

.canva-title strong {
  font: 900 20px 'Montserrat Plate', Arial, sans-serif;
  text-transform: uppercase;
}

.canva-title span {
  color: #c9ddec;
  font-size: 11px;
}

.canva-city {
  text-align: center;
  font: 900 36px 'Montserrat Plate', Arial, sans-serif;
  letter-spacing: .5px;
  text-transform: uppercase;
  overflow-wrap: anywhere;
}

.canva-unlp {
  width: 72px;
  height: 72px;
  object-fit: contain;
}

.canva-issue {
  display: flex;
  justify-content: center;
  gap: 16px;
  padding: 10px 24px;
  background: #d7eaf7;
}

.canva-issue div {
  display: grid;
  grid-template-columns: auto auto;
  align-items: center;
  gap: 8px;
  padding: 8px 16px;
  border-radius: 18px;
  background: white;
}

.canva-issue span {
  color: #526474;
  font-size: 11px;
  text-transform: uppercase;
}

.canva-issue strong {
  color: #153b5b;
  font: 900 17px 'Montserrat Plate', Arial, sans-serif;
}

.canva-day {
  min-height: 0;
  display: grid;
  grid-template-rows: 72px 1fr;
  color: white;
  background: #0f4d70;
}

.canva-day-light {
  background: #5e9bc7;
}

.canva-day-header {
  display: grid;
  grid-template-columns: 150px 1fr;
  align-items: center;
  padding: 10px 16px;
  background: rgb(8 43 65 / 28%);
}

.canva-day-header h2 {
  margin: 0;
  font: 900 28px 'Montserrat Plate', Arial, sans-serif;
  text-transform: uppercase;
}

.canva-day-header time {
  display: block;
  margin-top: 2px;
  color: #d9ebf7;
  font-size: 11px;
}

.canva-period-labels {
  display: grid;
  grid-template-columns: repeat(var(--period-count), minmax(0, 1fr));
  gap: 8px;
}

.canva-period-labels span {
  padding: 6px 8px;
  border-radius: 18px;
  background: #dcebf6;
  color: #153b5b;
  font-size: 12px;
  font-weight: 800;
  text-align: center;
  text-transform: uppercase;
}

.canva-day-body {
  display: grid;
  grid-template-columns: 150px 1fr;
  min-height: 0;
}

.canva-temperatures {
  display: grid;
  align-content: center;
  gap: 10px;
  padding: 14px 12px;
  background: rgb(6 33 50 / 24%);
  text-align: center;
}

.canva-temperatures > span {
  font-size: 11px;
  font-weight: 800;
  letter-spacing: .6px;
  text-transform: uppercase;
}

.canva-temperatures dl,
.canva-temperatures dd {
  margin: 0;
}

.canva-temperatures dl {
  display: grid;
  gap: 10px;
}

.canva-temperatures dt {
  font-size: 11px;
  text-transform: uppercase;
}

.canva-temperatures dd {
  display: grid;
  justify-items: center;
  font: 900 26px 'Montserrat Plate', Arial, sans-serif;
}

.canva-temperatures small {
  font-size: 15px;
}

.canva-period-grid {
  display: grid;
  grid-template-columns: repeat(var(--period-count), minmax(0, 1fr));
  min-width: 0;
}

.canva-period {
  display: grid;
  grid-template-rows: 110px 92px 1fr;
  justify-items: center;
  align-items: center;
  gap: 6px;
  padding: 12px 8px;
  border-left: 1px solid rgb(255 255 255 / 18%);
  text-align: center;
}

.canva-period-with-temperature {
  grid-template-rows: 110px 46px 92px 1fr;
}

.canva-period :deep(.forecast-weather-symbol) {
  width: 96px;
  height: 96px;
  object-fit: contain;
}

.canva-period-temperature {
  font: 900 34px 'Montserrat Plate', Arial, sans-serif;
}

.canva-wind {
  display: grid;
  justify-items: center;
  align-content: center;
  gap: 4px;
  width: 100%;
  min-height: 72px;
  font-size: 12px;
  font-weight: 700;
  text-transform: capitalize;
}

.canva-wind :deep(.plate-arrow) {
  width: 30px;
  height: 30px;
  color: white;
}

.canva-weather {
  display: grid;
  align-content: center;
  gap: 5px;
  width: 100%;
  min-height: 76px;
  padding: 8px;
  box-sizing: border-box;
  border-radius: 12px;
  background: rgb(255 255 255 / 13%);
  font-size: 12px;
  font-weight: 700;
  line-height: 1.25;
}

.canva-weather small {
  color: #dcebf6;
  font-size: 10px;
}
</style>
