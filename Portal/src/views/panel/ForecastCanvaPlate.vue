<script setup>
import { computed } from 'vue'
import ForecastWindArrow from '../ForecastWindArrow.vue'

const props = defineProps({
  cityName: { type: String, required: true },
  forecast: { type: Object, required: true },
  publicationDate: { type: String, required: true },
  plate: { type: Number, required: true },
})

const exportAssets = import.meta.glob('../../assets/forecast-export/*.{png,jfif}', {
  eager: true,
  import: 'default',
})

const days = computed(() => props.forecast.days.filter(
  ({ number }) => Math.ceil(number / 2) === props.plate,
))

const hasSuburban = computed(() => days.value.some(day => Boolean(day.suburban)))

function asset(name) {
  return exportAssets[`../../assets/forecast-export/${name}`]
}

function dayTitle(day) {
  return day.label.split(' — ').at(-1).toUpperCase()
}

function shortDate(date) {
  const [year, month, day] = date.split('-')
  const months = ['ENE', 'FEB', 'MAR', 'ABR', 'MAY', 'JUN', 'JUL', 'AGO', 'SEP', 'OCT', 'NOV', 'DIC']
  return `${day}/${months[Number(month) - 1]}/${year.slice(-2)}`
}

function temperature(value) {
  return value == null || value === '' ? '—' : `${value}°C`
}

function weatherIcon(period) {
  const condition = period.condition.toLowerCase()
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
    'lluvia intermitente': 'Nublado_lluvia_intermitente',
    'nublado con lluvia intermitente': 'Nublado_lluvia_intermitente',
  }
  const base = templates[condition]
  if (!base) return asset('default.png')

  const night = ['noche', 'madrugada', 'tarde_noche'].includes(period.period)
  const light = night ? 'noche' : 'dia'
  if (base === 'Neblina') return asset('Neblina.png')

  const windy = {
    Lluvia: 'Lluvias',
    Tormentas: 'Lluvias_tormentas',
    Nublado_lluvia_intermitente: 'Nublado_lluvia_intermitente',
  }
  const windBase = windy[base] ?? base
  const windIcon = asset(`${windBase}_${light}_viento.png`)
  if (period.gusts && windIcon) return windIcon
  return asset(`${base}_${light}.png`) || asset('default.png')
}

function periodShortLabel(label) {
  return label.replace(' / ', '/').toUpperCase()
}

function hasRainChance(period) {
  return Boolean(
    period.precipitation
    && period.probability
    && !['0', 'sin_probabilidad'].includes(period.probability),
  )
}

function weatherText(period) {
  if (hasRainChance(period)) {
    return `${period.precipitation} prob. de ${period.condition}`
  }
  return period.condition.charAt(0).toUpperCase() + period.condition.slice(1)
}

function description(day) {
  const skies = day.periods.map(period => period.sky.toLowerCase())
  const sky = skies[0] === skies[1]
    ? skies[0]
    : `${skies[0]} a ${skies[1]}`
  const precipitation = day.periods.find(hasRainChance)
  return precipitation
    ? `Cielo ${sky} con probabilidad de ${precipitation.condition}.`
    : `Cielo ${sky}.`
}

function windSummary(periods) {
  const [first, last] = periods
  if (!first.wind && !last.wind) return '—'
  let text = (first.wind || last.wind).toLowerCase()
  if (first.wind && last.wind && first.wind !== last.wind) {
    if (first.direction === last.direction) {
      text = `${first.intensity} a ${last.wind.toLowerCase()}`
    } else if (first.intensity === last.intensity) {
      text += ` rotando al ${last.direction}`
    } else {
      text += ` rotando a ${last.wind.toLowerCase()}`
    }
  }
  return `Vientos ${text}.`
}

function gustSummary(periods) {
  const [first, last] = periods
  if (first.gusts && last.gusts) {
    return first.gusts === last.gusts
      ? `Ráfagas de ${first.gusts} km/h.`
      : `Ráfagas de ${first.gusts} y ${last.gusts} km/h.`
  }
  if (first.gusts) return `Ráfagas de ${first.gusts} km/h.`
  if (last.gusts) return `Ráfagas de ${last.gusts} km/h.`
  return ''
}

function windBandText(period) {
  if (period.gusts) return `Ráfagas: ${period.gusts} km/h`
  return period.wind || '—'
}

function periodDirections(periods) {
  return periods.map(period => period.direction).filter(Boolean)
}
</script>

<template>
  <article class="ig-plate" :class="{ 'ig-plate-extended': plate === 2 }">
    <header class="ig-header">
      <img
        class="ig-logo-fcag"
        :src="asset('Logo astronomicas y geofisicas.png')"
        alt="Facultad de Ciencias Astronómicas y Geofísicas"
      >
      <img
        class="ig-logo-group"
        :src="asset('Logo pronounlp.jfif')"
        alt="Grupo de Pronóstico"
      >
      <div class="ig-city">{{ cityName }}</div>
      <img
        class="ig-logo-unlp"
        :src="asset('Logo unlp.png')"
        alt="UNLP"
      >
      <div class="ig-ribbon">
        {{ plate === 1 ? 'PRONÓSTICO METEOROLÓGICO' : 'PRONÓSTICO EXTENDIDO' }}
      </div>
    </header>

    <template v-if="plate === 1">
      <div class="ig-issue-pill">
        <strong class="ig-issue-date">{{ publicationDate }}</strong>
        <span class="ig-issue-divider" aria-hidden="true" />
        <span class="ig-issue-label">HORA DE<br>EMISIÓN</span>
        <strong class="ig-issue-time">{{ forecast.issuedAt }} HS</strong>
      </div>

      <div class="ig-days-stack">
        <section
          v-for="day in days"
          :key="day.date"
          class="ig-day-card"
          :class="{ 'ig-day-light': day.number % 2 === 0 }"
          :style="{ '--period-count': day.periods.length }"
        >
          <div class="ig-day-top">
            <div class="ig-day-left">
              <h2 class="ig-day-name">{{ dayTitle(day) }}</h2>
              <div class="ig-temp-tab">
                <span class="ig-temp-title">TEMPERATURA</span>
                <div class="ig-temp-pair">
                  <div class="ig-temp-col">
                    <span class="ig-temp-kind">MIN</span>
                    <div class="ig-temp-reading">
                      <img :src="asset('Tmin.png')" alt="">
                      <div class="ig-temp-values">
                        <strong>{{ temperature(day.min) }}</strong>
                        <small v-if="day.suburban">{{ temperature(day.suburban.min) }}*</small>
                      </div>
                    </div>
                  </div>
                  <div class="ig-temp-col">
                    <span class="ig-temp-kind">MAX</span>
                    <div class="ig-temp-reading">
                      <img :src="asset('Tmax.png')" alt="">
                      <div class="ig-temp-values">
                        <strong>{{ temperature(day.max) }}</strong>
                        <small v-if="day.suburban">{{ temperature(day.suburban.max) }}*</small>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <div class="ig-day-periods-wrap">
              <div class="ig-period-bar">
                <span v-for="period in day.periods" :key="period.period">
                  {{ periodShortLabel(period.label) }}
                </span>
              </div>
              <div class="ig-period-icons">
                <div
                  v-for="period in day.periods"
                  :key="period.period"
                  class="ig-period-cell"
                >
                  <img class="ig-weather-icon" :src="weatherIcon(period)" alt="">
                  <strong class="ig-period-temp">{{ temperature(period.temperature) }}</strong>
                </div>
              </div>
            </div>
          </div>

          <div class="ig-band ig-band-wind">
            <div class="ig-band-label">Vientos</div>
            <div class="ig-band-cols">
              <div v-for="period in day.periods" :key="period.period" class="ig-band-cell">
                <span>{{ windBandText(period) }}</span>
              </div>
            </div>
          </div>

          <div class="ig-band ig-band-weather">
            <div class="ig-band-label">Tiempo</div>
            <div class="ig-band-cols">
              <div v-for="period in day.periods" :key="period.period" class="ig-band-cell">
                <span>{{ weatherText(period) }}</span>
              </div>
            </div>
          </div>
        </section>
      </div>
    </template>

    <template v-else>
      <div class="ig-ext-grid">
        <section
          v-for="day in days"
          :key="day.date"
          class="ig-ext-card"
          :class="{ 'ig-ext-light': day.number % 2 === 1 }"
        >
          <header class="ig-ext-header">
            <h2>{{ dayTitle(day) }}</h2>
            <time :datetime="day.date">{{ shortDate(day.date) }}</time>
          </header>

          <div class="ig-ext-periods">
            <span v-for="period in day.periods" :key="period.period" class="ig-ext-pill">
              {{ periodShortLabel(period.label) }}
            </span>
          </div>

          <div class="ig-ext-icons">
            <img
              v-for="period in day.periods"
              :key="period.period"
              :src="weatherIcon(period)"
              alt=""
            >
          </div>

          <div class="ig-ext-temps">
            <div class="ig-ext-temp-col">
              <span class="ig-ext-temp-kind">MIN</span>
              <div class="ig-ext-temp-reading">
                <img :src="asset('Tmin.png')" alt="">
                <div class="ig-ext-temp-values">
                  <strong>{{ temperature(day.min) }}</strong>
                  <small v-if="day.suburban">{{ temperature(day.suburban.min) }}*</small>
                </div>
              </div>
            </div>
            <div class="ig-ext-temp-col">
              <span class="ig-ext-temp-kind">MAX</span>
              <div class="ig-ext-temp-reading">
                <img :src="asset('Tmax.png')" alt="">
                <div class="ig-ext-temp-values">
                  <strong>{{ temperature(day.max) }}</strong>
                  <small v-if="day.suburban">{{ temperature(day.suburban.max) }}*</small>
                </div>
              </div>
            </div>
          </div>

          <p class="ig-ext-description">{{ description(day) }}</p>

          <div class="ig-ext-wind">
            <div class="ig-ext-arrows">
              <ForecastWindArrow
                v-for="(direction, index) in periodDirections(day.periods)"
                :key="`${direction}-${index}`"
                :direction="direction"
              />
            </div>
            <p>
              {{ windSummary(day.periods) }}
              <u v-if="gustSummary(day.periods)">{{ gustSummary(day.periods) }}</u>
            </p>
          </div>
        </section>
      </div>

      <p v-if="hasSuburban" class="ig-ext-note">* TEMPERATURA EN ZONA SUBURBANA</p>
    </template>
  </article>
</template>

<style scoped>
/* Tamaño estándar retrato Instagram (4:5): 1080 × 1350 px */
.ig-plate {
  --navy: #063d5d;
  --navy-border: #0a3c5c;
  --light-blue: #6aa2d3;
  --ice: #d5e8f6;
  --bg: #f1f2f4;
  width: 1080px;
  height: 1350px;
  overflow: hidden;
  display: grid;
  grid-template-rows: 154px 58px 1fr;
  box-sizing: border-box;
  padding: 16px 22px 18px;
  background: var(--bg);
  color: var(--navy);
  font-family: 'Portal Inter', Arial, sans-serif;
}

.ig-plate-extended {
  grid-template-rows: 154px 1fr auto;
  padding-bottom: 18px;
}

/* Encabezado institucional */
.ig-header {
  position: relative;
  display: grid;
  grid-template-columns: 230px 104px 1fr 220px;
  align-items: center;
  gap: 12px;
  margin-top: 12px;
  padding: 18px 26px 12px;
  border: 4px solid var(--navy-border);
  border-radius: 56px;
  background: #ffffff;
}

.ig-logo-fcag {
  width: 224px;
  height: 76px;
  object-fit: contain;
}

.ig-logo-group {
  width: 96px;
  height: 96px;
  object-fit: contain;
  justify-self: center;
}

.ig-city {
  text-align: center;
  color: #083d5e;
  font: 900 54px/1 'Montserrat Plate', Arial, sans-serif;
  letter-spacing: 0.5px;
  text-transform: uppercase;
  overflow-wrap: anywhere;
}

.ig-logo-unlp {
  width: 215px;
  height: 76px;
  object-fit: contain;
  justify-self: end;
}

.ig-ribbon {
  position: absolute;
  top: -17px;
  left: 50%;
  transform: translateX(-50%);
  padding: 6px 34px;
  border-radius: 999px;
  color: #ffffff;
  background: #083d5e;
  font: 900 18px/1.1 'Montserrat Plate', Arial, sans-serif;
  letter-spacing: 0.8px;
  text-transform: uppercase;
  white-space: nowrap;
}

/* Píldora de fecha y hora de emisión (Placa 1) */
.ig-issue-pill {
  position: relative;
  z-index: 2;
  justify-self: center;
  align-self: end;
  margin-bottom: -14px;
  display: flex;
  align-items: center;
  gap: 20px;
  padding: 8px 36px;
  border-radius: 999px;
  background: #c8def0;
  color: #083d5e;
}

.ig-issue-date,
.ig-issue-time {
  font: 900 26px/1 'Montserrat Plate', Arial, sans-serif;
  letter-spacing: 0.4px;
}

.ig-issue-divider {
  width: 2px;
  height: 28px;
  background: #4e7796;
}

.ig-issue-label {
  font-size: 13px;
  font-weight: 800;
  line-height: 1.15;
  text-align: center;
  letter-spacing: 0.4px;
}

/* Placa 1: Tarjetas horizontales apiladas */
.ig-days-stack {
  display: grid;
  grid-template-rows: 1fr 1fr;
  gap: 14px;
  min-height: 0;
}

.ig-day-card {
  display: grid;
  grid-template-rows: 1fr 104px 114px;
  border-radius: 42px;
  overflow: hidden;
  background: #074166;
  color: #ffffff;
}

.ig-day-light {
  background: #67a1d2;
}

.ig-day-top {
  display: grid;
  grid-template-columns: 248px 1fr;
  min-height: 0;
}

.ig-day-left {
  display: grid;
  grid-template-rows: auto 1fr;
  align-items: end;
  padding-top: 22px;
}

.ig-day-name {
  margin: 0 0 12px 24px;
  font: 900 44px/1 'Montserrat Plate', Arial, sans-serif;
  text-transform: uppercase;
}

.ig-temp-tab {
  align-self: stretch;
  display: grid;
  align-content: center;
  gap: 8px;
  padding: 12px 16px 12px 20px;
  border-top-right-radius: 38px;
  background: #6da5d5;
  color: #ffffff;
}

.ig-day-light .ig-temp-tab {
  background: #074166;
}

.ig-temp-title {
  text-align: center;
  font-size: 18px;
  font-weight: 800;
  font-style: italic;
  letter-spacing: 0.6px;
}

.ig-temp-pair {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 6px;
}

.ig-temp-col {
  display: grid;
  justify-items: center;
  gap: 4px;
}

.ig-temp-kind {
  font-size: 16px;
  font-weight: 800;
  font-style: italic;
  color: #e6f2fb;
}

.ig-temp-reading {
  display: flex;
  align-items: center;
  gap: 4px;
}

.ig-temp-reading img {
  width: 24px;
  height: 78px;
  object-fit: contain;
}

.ig-temp-values {
  display: grid;
  gap: 4px;
  text-align: left;
  line-height: 1.05;
}

.ig-temp-values strong {
  font-size: 25px;
  font-weight: 700;
}

.ig-temp-values small {
  font-size: 22px;
  font-weight: 600;
}

/* Columnas de períodos (Placa 1) */
.ig-day-periods-wrap {
  display: grid;
  grid-template-rows: auto 1fr;
  padding: 20px 18px 8px 14px;
  min-width: 0;
}

.ig-period-bar {
  display: grid;
  grid-template-columns: repeat(var(--period-count), minmax(0, 1fr));
  align-items: center;
  padding: 6px 8px;
  border-radius: 999px;
  background: rgb(255 255 255 / 16%);
}

.ig-day-light .ig-period-bar {
  background: rgb(255 255 255 / 35%);
}

.ig-period-bar span {
  text-align: center;
  font-size: 21px;
  font-weight: 700;
  letter-spacing: 0.4px;
  color: #d8eaf8;
}

.ig-day-light .ig-period-bar span {
  color: #16486b;
}

.ig-period-icons {
  display: grid;
  grid-template-columns: repeat(var(--period-count), minmax(0, 1fr));
  align-items: center;
  min-height: 0;
}

.ig-period-cell {
  display: grid;
  justify-items: center;
  align-content: center;
  gap: 4px;
}

.ig-weather-icon {
  width: 152px;
  height: 152px;
  object-fit: contain;
}

.ig-period-temp {
  font: 900 35px/1 'Montserrat Plate', Arial, sans-serif;
}

/* Bandas horizontales Vientos y Tiempo (Placa 1): celeste, azul, azul, celeste */
.ig-band {
  display: grid;
  grid-template-columns: 248px 1fr;
  align-items: center;
}

.ig-band-wind {
  background: #d5e8f6;
  color: #073f62;
}

.ig-band-weather {
  background: #074166;
  color: #ffffff;
}

.ig-day-light .ig-band-wind {
  background: #074166;
  color: #ffffff;
}

.ig-day-light .ig-band-weather {
  background: #d5e8f6;
  color: #073f62;
}

.ig-band-label {
  padding-left: 24px;
  font: 900 39px/1 'Montserrat Plate', Arial, sans-serif;
}

.ig-band-cols {
  display: grid;
  grid-template-columns: repeat(var(--period-count), minmax(0, 1fr));
  padding: 0 18px 0 14px;
}

.ig-band-cell {
  display: grid;
  justify-items: center;
  align-content: center;
  padding: 0 6px;
  text-align: center;
}

.ig-band-wind .ig-band-cell {
  font-size: 28px;
  font-weight: 800;
  line-height: 1.12;
}

.ig-band-weather .ig-band-cell {
  font-size: 24px;
  font-weight: 800;
  line-height: 1.12;
}

.ig-day-light .ig-band-wind .ig-band-cell {
  font-size: 26px;
}

.ig-day-light .ig-band-weather .ig-band-cell {
  font-size: 21.5px;
}

/* Placa 2: Pronóstico Extendido */
.ig-ext-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 28px;
  padding: 22px 14px 12px;
  min-height: 0;
}

.ig-ext-card {
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 22px;
  min-width: 0;
  padding: 34px 20px 30px;
  border-radius: 68px;
  color: #ffffff;
  background: #063d5d;
  text-align: center;
}

.ig-ext-light {
  background: #6ea3d4;
}

.ig-ext-header h2 {
  margin: 0;
  font: 900 62px/0.98 'Montserrat Plate', Arial, sans-serif;
  text-transform: uppercase;
}

.ig-ext-header time {
  display: block;
  margin-top: 8px;
  color: #e6f2fb;
  font: 400 40px/1 'Montserrat Plate', Arial, sans-serif;
}

.ig-ext-periods {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
  align-items: center;
}

.ig-ext-pill {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 7px 10px;
  border-radius: 999px;
  background: #1b5478;
  color: #dcecf8;
  font-size: 14.5px;
  font-weight: 800;
  letter-spacing: 0.2px;
  white-space: nowrap;
}

.ig-ext-light .ig-ext-pill {
  background: #cce1f2;
  color: #093e60;
}

.ig-ext-icons {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  align-items: center;
  gap: 8px;
  margin: 4px 0;
}

.ig-ext-icons img {
  width: 204px;
  height: 204px;
  object-fit: contain;
  justify-self: center;
}

.ig-ext-temps {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  align-items: center;
  gap: 12px;
  padding: 0 24px;
}

.ig-ext-temp-col {
  display: grid;
  justify-items: center;
  gap: 6px;
}

.ig-ext-temp-kind {
  font-size: 22px;
  font-weight: 800;
  font-style: italic;
  color: #dcecf8;
}

.ig-ext-temp-reading {
  display: flex;
  align-items: center;
  gap: 8px;
}

.ig-ext-temp-reading img {
  width: 32px;
  height: 92px;
  object-fit: contain;
}

.ig-ext-temp-values {
  display: grid;
  gap: 4px;
  text-align: left;
  line-height: 1.08;
}

.ig-ext-temp-values strong {
  font-size: 34px;
  font-weight: 700;
}

.ig-ext-temp-values small {
  font-size: 30px;
  font-weight: 600;
}

.ig-ext-description {
  margin: 6px 0 0;
  padding: 0 10px;
  font-size: 28px;
  font-weight: 800;
  line-height: 1.24;
}

.ig-ext-wind {
  display: grid;
  align-content: center;
  gap: 16px;
  margin-top: 4px;
}

.ig-ext-arrows {
  display: flex;
  justify-content: center;
  gap: 34px;
}

.ig-ext-arrows :deep(.plate-arrow) {
  width: 52px;
  height: 52px;
  color: #ffffff;
}

.ig-ext-wind p {
  margin: 0;
  padding: 0 6px;
  font-size: 28px;
  font-weight: 800;
  line-height: 1.24;
}

.ig-ext-wind u {
  text-underline-offset: 4px;
}

.ig-ext-note {
  margin: 2px 0 0;
  color: #204966;
  font-size: 18px;
  font-weight: 600;
  text-align: center;
  letter-spacing: 0.6px;
  text-transform: uppercase;
}
</style>
