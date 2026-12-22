<script setup>
import { computed, onBeforeUnmount, reactive, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getForecast, toPlate } from '../../forecastApi.js'
import { listCities, saveForecast } from '../../forecasts/forecastPanelApi.js'
import { useSessionStore } from '../../stores/session.js'
import ForecastPlate from '../ForecastPlate.vue'
import ForecastNumberStepper from './ForecastNumberStepper.vue'

const route = useRoute()
const router = useRouter()
const session = useSessionStore()
const cities = ref([])
const loading = ref(true)
const ready = ref(false)
const saving = ref(false)
const error = ref('')
const fieldErrors = ref({})
const serverWarnings = ref([])
const generalErrors = reactive({
  cityId: '',
  publicationDate: '',
  publicationTime: '',
})
const saved = ref(false)
const stepIndex = ref(0)
const formElement = ref(null)
const publicationDateInput = ref(null)
const timeFieldRef = ref(null)
const timePickerOpen = ref(false)
const hours = Array.from({ length: 12 }, (_, index) => String(index + 1).padStart(2, '0'))
const minutes = Array.from({ length: 60 }, (_, index) => String(index).padStart(2, '0'))
const periods = ['AM', 'PM']
let loadController

function localDateString(date = new Date()) {
  return new Intl.DateTimeFormat('en-CA', {
    timeZone: 'America/Argentina/Buenos_Aires',
  }).format(date)
}

const minimumPublicationDate = localDateString()

const days = [
  { number: 1, title: 'Día 1 — hoy', periods: ['manana', 'tarde', 'noche'] },
  { number: 2, title: 'Día 2 — mañana', periods: ['madrugada', 'manana', 'tarde', 'noche'] },
  { number: 3, title: 'Día 3', periods: ['madrugada_manana', 'tarde_noche'] },
  { number: 4, title: 'Día 4', periods: ['madrugada_manana', 'tarde_noche'] },
]
const stepTitles = ['Información general', ...days.map(({ title }) => title), 'Revisión']
const finalStep = stepTitles.length - 1
const periodLabels = {
  madrugada: 'Madrugada',
  manana: 'Mañana',
  tarde: 'Tarde',
  noche: 'Noche',
  madrugada_manana: 'Madrugada / Mañana',
  tarde_noche: 'Tarde / Noche',
}
const conditions = [
  'despejado',
  'ligeramente nublado',
  'algo nublado',
  'parcialmente nublado',
  'cubierto',
  'neblinas',
  'nieblas',
  'lluvias',
  'lluvias aisladas',
  'lloviznas',
  'lluvias y tormentas',
  'lluvias y tormentas aisladas',
  'tormentas aisladas',
]
const rainyConditions = [
  'lluvias',
  'lluvias aisladas',
  'lloviznas',
  'lluvias y tormentas',
  'lluvias y tormentas aisladas',
  'tormentas aisladas',
]
const probabilities = [
  { value: 'sin_probabilidad', label: 'Sin probabilidad' },
  { value: '0-10', label: '0 a 10 % (muy baja)' },
  { value: '10-40', label: '10 a 40 % (baja)' },
  { value: '40-70', label: '40 a 70 % (media)' },
  { value: '70-100', label: '70 a 100 % (alta)' },
]
const windIntensities = ['leves', 'moderados', 'regulares', 'fuertes']
const windDirections = ['norte', 'noreste', 'este', 'sudeste', 'sur', 'sudoeste', 'oeste', 'noroeste']

function capitalize(text) {
  return text ? text.charAt(0).toUpperCase() + text.slice(1) : ''
}

function probabilityLabel(value) {
  return probabilities.find(item => item.value === value)?.label || value
}

function blankSlot() {
  return { condition: '', probability: '', temperature: '', intensity: '', direction: '', gusts: '' }
}

function blankForm() {
  return {
    cityId: '',
    publicationDate: '',
    publicationTime: '',
    temperatures: Object.fromEntries(days.map(({ number }) => [
      number,
      { min: '', max: '', min_urban: '', max_urban: '', min_suburban: '', max_suburban: '' },
    ])),
    slots: Object.fromEntries(days.map(({ number, periods }) => [
      number,
      Object.fromEntries(periods.map((period) => [period, blankSlot()])),
    ])),
  }
}

const form = reactive(blankForm())
const isEditing = computed(() => Boolean(route.params.id))
const selectedCity = computed(() => cities.value.find(({ id }) => String(id) === form.cityId))
const splitTemperatures = computed(() => selectedCity.value?.splits_urban_suburban === true)
const previewCityName = computed(() => selectedCity.value?.name || 'Seleccioná una ciudad')
const publicationDateDisplay = computed(() => {
  if (!form.publicationDate) return 'Seleccioná una fecha'
  const [year, month, day] = form.publicationDate.split('-')
  return `${day}/${month}/${year}`
})
const publicationTimeDisplay = computed(() => (
  form.publicationTime ? `${form.publicationTime} hs` : 'Seleccioná una hora'
))
const selectedHour24 = computed(() => (
  form.publicationTime ? form.publicationTime.split(':')[0] : ''
))
const selectedHour = computed(() => {
  if (!selectedHour24.value) return ''
  const hour = Number(selectedHour24.value)
  return String(hour % 12 || 12).padStart(2, '0')
})
const selectedPeriod = computed(() => (
  selectedHour24.value && Number(selectedHour24.value) >= 12 ? 'PM' : 'AM'
))
const selectedMinute = computed(() => (form.publicationTime ? form.publicationTime.split(':')[1] : ''))
const previewForecast = computed(() => {
  const baseDate = form.publicationDate || localDateString()
  const [year, month, day] = baseDate.split('-').map(Number)
  const previewNow = new Date(`${baseDate}T12:00:00-03:00`)

  return toPlate({
    city: {
      name: previewCityName.value,
      splits_urban_suburban: splitTemperatures.value,
    },
    publication_time: form.publicationTime,
    updated_at: null,
    daily_temperatures: days.map(({ number }) => {
      const temperatures = form.temperatures[number]
      return splitTemperatures.value
        ? {
            day: number,
            min_urban: temperatures.min_urban === '' ? '' : Number(temperatures.min_urban),
            max_urban: temperatures.max_urban === '' ? '' : Number(temperatures.max_urban),
            min_suburban: temperatures.min_suburban === '' ? '' : Number(temperatures.min_suburban),
            max_suburban: temperatures.max_suburban === '' ? '' : Number(temperatures.max_suburban),
          }
        : {
            day: number,
            min: temperatures.min === '' ? '' : Number(temperatures.min),
            max: temperatures.max === '' ? '' : Number(temperatures.max),
          }
    }),
    days: days.map(({ number, periods }) => ({
      day: number,
      date: new Date(Date.UTC(year, month - 1, day + number - 1)).toISOString().slice(0, 10),
      slots: periods.map((period) => {
        const slot = form.slots[number][period]
        return {
          period,
          condition: slot.condition,
          temperature: slot.temperature === '' ? '' : Number(slot.temperature),
          precipitation_probability: slot.probability && slot.probability !== 'sin_probabilidad'
            ? slot.probability
            : null,
          wind: {
            intensity: slot.intensity,
            direction: slot.direction,
            gusts_kmh: slot.gusts === '' ? null : Number(slot.gusts),
          },
        }
      }),
    })),
  }, previewNow)
})
const temperatureFields = computed(() => splitTemperatures.value
  ? [
      { key: 'min_urban', label: 'Mínima urbana' },
      { key: 'min_suburban', label: 'Mínima suburbana' },
      { key: 'max_urban', label: 'Máxima urbana' },
      { key: 'max_suburban', label: 'Máxima suburbana' },
    ]
  : [
      { key: 'min', label: 'Temperatura mínima' },
      { key: 'max', label: 'Temperatura máxima' },
    ])
const fieldErrorEntries = computed(() => Object.entries(fieldErrors.value))
const clientWarnings = computed(() => {
  const warnings = []
  for (const day of days) {
    for (const field of temperatureFields.value) {
      const value = form.temperatures[day.number][field.key]
      if (value === '') continue
      const temperature = Number(value)
      if (field.key.startsWith('min') && temperature < -10) {
        warnings.push(`${field.label} del ${day.title} (${temperature} °C) es inferior a -10 °C.`)
      }
      if (field.key.startsWith('max') && temperature > 45) {
        warnings.push(`${field.label} del ${day.title} (${temperature} °C) supera los 45 °C.`)
      }
    }
    for (const period of day.periods) {
      const gusts = form.slots[day.number][period].gusts
      if (gusts === '') continue
      if (Number(gusts) < 0) warnings.push(`Las ráfagas de ${day.title}, ${periodLabels[period]}, tienen un valor negativo.`)
      if (Number(gusts) > 150) warnings.push(`Las ráfagas de ${day.title}, ${periodLabels[period]}, superan los 150 km/h.`)
    }
  }
  return warnings
})
const warningMessages = computed(() => serverWarnings.value.length
  ? serverWarnings.value.map(({ message }) => message)
  : clientWarnings.value)
const currentDay = computed(() => days[stepIndex.value - 1])

function resetForm() {
  Object.assign(form, blankForm())
}

function populateForm(forecast) {
  form.cityId = String(forecast.city_id)
  form.publicationDate = forecast.publication_date
  form.publicationTime = forecast.publication_time

  for (const temperature of forecast.daily_temperatures) {
    Object.assign(form.temperatures[temperature.day], temperature)
  }

  for (const day of forecast.days) {
    for (const slot of day.slots) {
      form.slots[day.day][slot.period] = {
        condition: slot.condition || '',
        probability: slot.precipitation_probability === '0'
          ? 'sin_probabilidad'
          : (slot.precipitation_probability || ''),
        temperature: slot.temperature ?? '',
        intensity: slot.wind?.intensity || '',
        direction: slot.wind?.direction || '',
        gusts: slot.wind?.gusts_kmh ?? '',
      }
    }
  }
}

async function loadForm() {
  loadController?.abort()
  loadController = new AbortController()
  const { signal } = loadController
  loading.value = true
  ready.value = false
  error.value = ''
  fieldErrors.value = {}
  serverWarnings.value = []
  saved.value = false
  stepIndex.value = 0

  resetForm()
  try {
    cities.value = await listCities(signal)
    if (signal.aborted) return
    if (!cities.value.length) {
      error.value = 'No hay ciudades habilitadas. Revisá que la base esté inicializada.'
      return
    }
    if (route.params.id) {
      const forecast = await getForecast(route.params.id, signal)
      if (signal.aborted) return
      if (!forecast) {
        error.value = 'El pronóstico no existe o fue eliminado.'
        return
      }
      if (forecast.status === 'published') {
        error.value = 'Un pronóstico publicado ya no se puede editar.'
        return
      }
      populateForm(forecast)
    }
    ready.value = true
  } catch (failure) {
    if (!signal.aborted) error.value = failure.message || 'No pudimos cargar los datos del formulario.'
  } finally {
    if (!signal.aborted) loading.value = false
  }
}

function makePayload() {
  return {
    city_id: Number(form.cityId),
    publication_date: form.publicationDate,
    publication_time: form.publicationTime,
    daily_temperatures: days.map(({ number }) => ({
      day: number,
      ...Object.fromEntries(temperatureFields.value.map(({ key }) => [
        key,
        Number(form.temperatures[number][key]),
      ])),
    })),
    days: days.map(({ number, periods }) => ({
      day: number,
      slots: periods.map((period) => {
        const slot = form.slots[number][period]
        return {
          period,
          condition: slot.condition,
          precipitation_probability: slot.probability || null,
          ...(number <= 2 ? { temperature: Number(slot.temperature) } : {}),
          wind: {
            intensity: slot.intensity,
            direction: slot.direction,
            gusts_kmh: slot.gusts === '' ? null : Number(slot.gusts),
          },
        }
      }),
    })),
  }
}

async function submitForecast() {
  if (stepIndex.value < finalStep) {
    nextStep()
    return
  }
  if (saving.value || saved.value) return

  saving.value = true
  error.value = ''
  fieldErrors.value = {}
  serverWarnings.value = []
  try {
    const result = await saveForecast(route.params.id, makePayload(), session.csrfToken)
    saved.value = true
    serverWarnings.value = result.warnings || []
    if (!serverWarnings.value.length) await router.push({ name: 'forecasts' })
  } catch (failure) {
    error.value = failure.message || 'No pudimos guardar el pronóstico.'
    fieldErrors.value = failure.fields || {}
    const firstDayError = Object.keys(fieldErrors.value)
      .map((field) => field.match(/^(?:daily_temperatures|days)\.(\d+)/)?.[1])
      .find(Boolean)
    stepIndex.value = firstDayError ? Number(firstDayError) : 0
  } finally {
    saving.value = false
  }
}

function nextStep() {
  if (stepIndex.value === 0) {
    if (!validateGeneralStep()) return
  } else if (!formElement.value?.reportValidity()) {
    return
  }
  stepIndex.value = Math.min(stepIndex.value + 1, finalStep)
}

function validateGeneralStep() {
  generalErrors.cityId = form.cityId ? '' : 'Seleccioná una ciudad.'
  generalErrors.publicationDate = !form.publicationDate
    ? 'Seleccioná una fecha de publicación.'
    : form.publicationDate < minimumPublicationDate
      ? 'La fecha no puede ser anterior a hoy.'
      : ''
  generalErrors.publicationTime = form.publicationTime
    ? ''
    : 'Seleccioná una hora de publicación.'
  return !generalErrors.cityId && !generalErrors.publicationDate && !generalErrors.publicationTime
}

function previousStep() {
  stepIndex.value = Math.max(stepIndex.value - 1, 0)
}

function openDatePicker() {
  const input = publicationDateInput.value
  if (!input || saving.value || saved.value) return
  if (typeof input.showPicker === 'function') input.showPicker()
  else input.click()
}

function toggleTimePicker() {
  if (saving.value || saved.value) return
  timePickerOpen.value = !timePickerOpen.value
}

function to24Hour(hour, period) {
  const hourNumber = Number(hour)
  if (period === 'AM') return hourNumber === 12 ? '00' : String(hourNumber).padStart(2, '0')
  return hourNumber === 12 ? '12' : String(hourNumber + 12).padStart(2, '0')
}

function selectHour(hour) {
  const minute = selectedMinute.value || '00'
  form.publicationTime = `${to24Hour(hour, selectedPeriod.value)}:${minute}`
  generalErrors.publicationTime = ''
}

function selectMinute(minute) {
  const hour = selectedHour.value || '12'
  form.publicationTime = `${to24Hour(hour, selectedPeriod.value)}:${minute}`
  generalErrors.publicationTime = ''
}

function selectPeriod(period) {
  const hour = selectedHour.value || '12'
  const minute = selectedMinute.value || '00'
  form.publicationTime = `${to24Hour(hour, period)}:${minute}`
  generalErrors.publicationTime = ''
}

function handleDocumentPointerDown(event) {
  if (!timePickerOpen.value) return
  if (timeFieldRef.value && !timeFieldRef.value.contains(event.target)) {
    timePickerOpen.value = false
  }
}

watch(timePickerOpen, (open) => {
  if (open) document.addEventListener('pointerdown', handleDocumentPointerDown)
  else document.removeEventListener('pointerdown', handleDocumentPointerDown)
})

watch(() => route.params.id, loadForm, { immediate: true })
onBeforeUnmount(() => {
  loadController?.abort()
  document.removeEventListener('pointerdown', handleDocumentPointerDown)
})
</script>

<template>
  <main class="news-page news-form-page forecast-form-page">
    <header class="news-panel-toolbar">
      <div>
        <h1>{{ isEditing ? 'Editar pronóstico' : 'Cargar pronóstico' }}</h1>
        <p class="news-intro">Completá la información paso a paso. Podés volver a los pasos anteriores.</p>
      </div>
      <RouterLink class="news-back" :to="{ name: 'forecasts' }">Volver al listado</RouterLink>
    </header>

    <p v-if="loading" role="status">Cargando formulario…</p>
    <div v-else-if="error && !ready" class="forecast-form-message forecast-form-error" role="alert">
      {{ error }}
      <button class="forecast-form-retry" type="button" @click="loadForm">Reintentar</button>
    </div>

    <template v-else-if="ready">
      <p v-if="error" class="forecast-form-message forecast-form-error" role="alert">{{ error }}</p>
      <ul v-if="fieldErrorEntries.length" class="forecast-form-field-errors" aria-label="Errores de validación">
        <li v-for="[field, message] in fieldErrorEntries" :key="field">
          {{ field }}: {{ message }}
        </li>
      </ul>

      <div v-if="saved" class="forecast-form-message forecast-form-success" role="status">
        Pronóstico guardado correctamente.
        <RouterLink :to="{ name: 'forecasts' }">Volver al listado</RouterLink>
      </div>

      <nav class="forecast-step-nav" aria-label="Pasos para cargar el pronóstico">
        <span>Paso {{ stepIndex + 1 }} de {{ finalStep + 1 }}: {{ stepTitles[stepIndex] }}</span>
        <ol>
          <li v-for="(title, index) in stepTitles" :key="title">
            <button
              type="button"
              :aria-current="index === stepIndex ? 'step' : undefined"
              :disabled="index >= stepIndex || saving"
              :title="title"
              @click="stepIndex = index"
            >
              {{ index + 1 }}
            </button>
          </li>
        </ol>
      </nav>

      <div class="wizard-live-layout">
        <form ref="formElement" class="forecast-form" novalidate @submit.prevent="submitForecast">
        <section v-if="stepIndex === 0" class="forecast-form-section">
          <h2>Información general</h2>
          <p>Pronosticador: <strong>{{ session.fullName || 'Usuario autenticado' }}</strong></p>
          <div class="forecast-form-general">
            <label>
              Ciudad *
              <select
                v-model="form.cityId"
                required
                :aria-invalid="Boolean(generalErrors.cityId)"
                :aria-describedby="generalErrors.cityId ? 'city-error' : undefined"
                :disabled="saving || saved"
                @change="generalErrors.cityId = ''"
              >
                <option value="" disabled>Seleccioná una ciudad</option>
                <option v-for="city in cities" :key="city.id" :value="String(city.id)">
                  {{ city.name }}{{ city.splits_urban_suburban ? ' (urbana y suburbana)' : '' }}
                </option>
              </select>
              <p v-if="generalErrors.cityId" id="city-error" class="field-error">
                {{ generalErrors.cityId }}
              </p>
            </label>
            <label>
              Fecha de publicación *
              <input
                class="forecast-date-display"
                type="text"
                :value="publicationDateDisplay"
                readonly
                aria-readonly="true"
                :aria-invalid="Boolean(generalErrors.publicationDate)"
                :aria-describedby="generalErrors.publicationDate ? 'publication-date-error' : undefined"
                :disabled="saving || saved"
                @mousedown.prevent
                @click="openDatePicker"
                @keydown.enter.prevent="openDatePicker"
                @keydown.space.prevent="openDatePicker"
              >
              <input
                ref="publicationDateInput"
                v-model="form.publicationDate"
                class="forecast-date-picker"
                type="date"
                :min="minimumPublicationDate"
                required
                tabindex="-1"
                aria-hidden="true"
                :disabled="saving || saved"
                @change="generalErrors.publicationDate = ''"
              >
              <p v-if="generalErrors.publicationDate" id="publication-date-error" class="field-error">
                {{ generalErrors.publicationDate }}
              </p>
            </label>
            <div ref="timeFieldRef" class="forecast-time-field">
              <label for="publication-time-display">Hora de publicación *</label>
              <input
                id="publication-time-display"
                class="forecast-time-display"
                type="text"
                :value="publicationTimeDisplay"
                readonly
                aria-readonly="true"
                :aria-expanded="timePickerOpen"
                :aria-invalid="Boolean(generalErrors.publicationTime)"
                :aria-describedby="generalErrors.publicationTime ? 'publication-time-error' : undefined"
                :disabled="saving || saved"
                @mousedown.prevent
                @click="toggleTimePicker"
                @keydown.enter.prevent="toggleTimePicker"
                @keydown.space.prevent="toggleTimePicker"
                @keydown.escape="timePickerOpen = false"
              >
              <div
                v-if="timePickerOpen"
                class="forecast-time-popover"
                role="dialog"
                aria-label="Seleccionar hora de publicación"
              >
                <div class="forecast-time-columns">
                  <div>
                    <p class="forecast-time-column-title">Hora</p>
                    <div class="forecast-time-list" role="listbox" aria-label="Horas">
                      <button
                        v-for="hour in hours"
                        :key="hour"
                        type="button"
                        class="forecast-time-option"
                        role="option"
                        :aria-selected="selectedHour === hour"
                        @click="selectHour(hour)"
                      >
                        {{ hour }}
                      </button>
                    </div>
                  </div>
                  <div>
                    <p class="forecast-time-column-title">Minutos</p>
                    <div class="forecast-time-list" role="listbox" aria-label="Minutos">
                      <button
                        v-for="minute in minutes"
                        :key="minute"
                        type="button"
                        class="forecast-time-option"
                        role="option"
                        :aria-selected="selectedMinute === minute"
                        @click="selectMinute(minute)"
                      >
                        {{ minute }}
                      </button>
                    </div>
                  </div>
                  <div>
                    <p class="forecast-time-column-title">Período</p>
                    <div class="forecast-time-period-list" role="listbox" aria-label="Período">
                      <button
                        v-for="period in periods"
                        :key="period"
                        type="button"
                        class="forecast-time-option"
                        role="option"
                        :aria-selected="selectedPeriod === period"
                        @click="selectPeriod(period)"
                      >
                        {{ period }}
                      </button>
                    </div>
                  </div>
                </div>
                <button
                  type="button"
                  class="forecast-time-done"
                  @click="timePickerOpen = false"
                >
                  Listo
                </button>
              </div>
              <p v-if="generalErrors.publicationTime" id="publication-time-error" class="field-error">
                {{ generalErrors.publicationTime }}
              </p>
            </div>
          </div>
        </section>

        <section v-else-if="currentDay" class="forecast-form-section">
          <h2>{{ currentDay.title }}</h2>
          <p v-if="splitTemperatures">
            Completá las temperaturas para las zonas urbana y suburbana.
          </p>
          <p v-else>Completá la temperatura mínima y máxima para este día.</p>

          <fieldset class="forecast-form-card forecast-day-temperatures">
            <legend>Temperaturas</legend>
            <label v-for="field in temperatureFields" :key="field.key">
              {{ field.label }} *
              <ForecastNumberStepper
                v-model="form.temperatures[currentDay.number][field.key]"
                :min="-20"
                :max="55"
                :default-start="15"
                unit="°C"
                label="La temperatura"
                required
                :disabled="saving || saved"
              />
            </label>
          </fieldset>

          <h3>Tramos horarios</h3>
          <p>La probabilidad de precipitación se exige cuando se pronostican lluvias, lloviznas o tormentas.</p>
          <div class="forecast-slot-grid">
            <fieldset
              v-for="period in currentDay.periods"
              :key="period"
              class="forecast-form-card forecast-slot-card"
            >
              <legend>{{ periodLabels[period] }}</legend>
              <label>
                Cielo / fenómeno *
                <select
                  v-model="form.slots[currentDay.number][period].condition"
                  required
                  :disabled="saving || saved"
                >
                  <option value="" disabled>Seleccioná una condición</option>
                  <option v-for="condition in conditions" :key="condition" :value="condition">
                    {{ capitalize(condition) }}
                  </option>
                </select>
              </label>
              <label>
                Probabilidad de precipitación
                <select
                  v-model="form.slots[currentDay.number][period].probability"
                  :required="rainyConditions.includes(form.slots[currentDay.number][period].condition)"
                  :disabled="saving || saved"
                >
                  <option value="">No corresponde / sin dato</option>
                  <option v-for="probability in probabilities" :key="probability.value" :value="probability.value">
                    {{ probability.label }}
                  </option>
                </select>
              </label>
              <label v-if="currentDay.number <= 2">
                Temperatura del tramo *
                <ForecastNumberStepper
                  v-model="form.slots[currentDay.number][period].temperature"
                  :min="-20"
                  :max="55"
                  :default-start="15"
                  unit="°C"
                  label="La temperatura"
                  required
                  :disabled="saving || saved"
                />
              </label>
              <label>
                Intensidad del viento *
                <select
                  v-model="form.slots[currentDay.number][period].intensity"
                  required
                  :disabled="saving || saved"
                >
                  <option value="" disabled>Seleccioná intensidad</option>
                  <option v-for="intensity in windIntensities" :key="intensity" :value="intensity">
                    {{ capitalize(intensity) }}
                  </option>
                </select>
              </label>
              <label>
                Dirección del viento *
                <select
                  v-model="form.slots[currentDay.number][period].direction"
                  required
                  :disabled="saving || saved"
                >
                  <option value="" disabled>Seleccioná dirección</option>
                  <option v-for="direction in windDirections" :key="direction" :value="direction">
                    {{ capitalize(direction) }}
                  </option>
                </select>
              </label>
              <label>
                Ráfagas (km/h), opcional
                <ForecastNumberStepper
                  v-model="form.slots[currentDay.number][period].gusts"
                  :min="0"
                  :max="250"
                  :default-start="10"
                  unit="km/h"
                  label="Las ráfagas"
                  placeholder="Sin ráfagas"
                  optional-clear
                  :disabled="saving || saved"
                />
              </label>
            </fieldset>
          </div>
          <p class="forecast-form-hint">El ícono de viento se muestra automáticamente cuando hay ráfagas.</p>
          <p v-if="currentDay.number >= 3" class="forecast-form-hint">
            En los Días 3 y 4 no se carga temperatura por tramo.
          </p>
        </section>

        <section v-else class="forecast-form-section">
          <h2>Revisá el pronóstico antes de guardarlo</h2>
          <dl class="forecast-review-general">
            <div><dt>Ciudad</dt><dd>{{ selectedCity?.name }}</dd></div>
            <div><dt>Publicación</dt><dd>{{ form.publicationDate }} · {{ form.publicationTime }}</dd></div>
            <div><dt>Pronosticador</dt><dd>{{ session.fullName || 'Usuario autenticado' }}</dd></div>
          </dl>
          <article v-for="day in days" :key="day.number" class="forecast-review-day">
            <h3>{{ day.title }}</h3>
            <p>
              <strong>Temperaturas:</strong>
              <span v-for="(field, fieldIndex) in temperatureFields" :key="field.key">
                {{ field.label }} {{ form.temperatures[day.number][field.key] }} °C<span v-if="fieldIndex < temperatureFields.length - 1"> · </span>
              </span>
            </p>
            <ul>
              <li v-for="period in day.periods" :key="period">
                <strong>{{ periodLabels[period] }}:</strong>
                {{ capitalize(form.slots[day.number][period].condition) }}
                <span v-if="day.number <= 2 && form.slots[day.number][period].temperature !== ''">
                  · {{ form.slots[day.number][period].temperature }} °C
                </span>
                · Viento {{ form.slots[day.number][period].intensity }}
                del {{ capitalize(form.slots[day.number][period].direction) }}
                <span v-if="form.slots[day.number][period].probability">
                  · Precipitación: {{ probabilityLabel(form.slots[day.number][period].probability) }}
                </span>
                <span v-if="form.slots[day.number][period].gusts !== ''">
                  · Ráfagas: {{ form.slots[day.number][period].gusts }} km/h
                </span>
              </li>
            </ul>
          </article>
          <ul v-if="warningMessages.length" class="forecast-form-warnings" aria-label="Advertencias">
            <li v-for="warning in warningMessages" :key="warning">{{ warning }}</li>
          </ul>
          <p v-else class="forecast-form-hint">No hay advertencias para los valores ingresados.</p>
        </section>

        <div class="forecast-form-actions">
          <RouterLink class="news-back" :to="{ name: 'forecasts' }">Cancelar</RouterLink>
          <button
            v-if="stepIndex > 0"
            class="forecast-secondary-button"
            type="button"
            :disabled="saving"
            @click="previousStep"
          >
            Anterior
          </button>
          <button
            v-if="stepIndex < finalStep"
            class="news-confirm-positive"
            type="button"
            :disabled="saving || saved"
            @click="nextStep"
          >
            Continuar
          </button>
          <button
            v-else
            class="news-confirm-positive"
            type="submit"
            :disabled="saving || saved"
          >
            {{ saving ? 'Guardando…' : isEditing ? 'Guardar cambios' : 'Guardar pronóstico' }}
          </button>
        </div>
        </form>

        <aside class="wizard-live-preview" aria-label="Vista previa del pronóstico">
          <div class="lp-head">
            <h2>Placa — vista previa</h2>
            <p>Se actualiza mientras cargás los datos, para que veas cómo va quedando el pronóstico.</p>
          </div>
          <div class="forecast-live-plate">
            <ForecastPlate
              :city-name="previewCityName"
              :forecast="previewForecast"
              :active-day="currentDay?.number"
            />
          </div>
        </aside>
      </div>
    </template>
  </main>
</template>
