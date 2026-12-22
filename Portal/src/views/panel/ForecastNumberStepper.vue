<script setup>
import { computed, onBeforeUnmount, ref } from 'vue'

const props = defineProps({
  modelValue: { type: [String, Number], default: '' },
  min: { type: Number, required: true },
  max: { type: Number, required: true },
  defaultStart: { type: Number, default: 15 },
  unit: { type: String, required: true },
  label: { type: String, required: true },
  placeholder: { type: String, default: '—' },
  required: Boolean,
  disabled: Boolean,
  optionalClear: Boolean,
})

const emit = defineEmits(['update:modelValue'])
const inputRef = ref(null)
let holdDelayTimer = null
let holdRepeatTimer = null

const hasValue = computed(() => props.modelValue !== '' && props.modelValue !== null && props.modelValue !== undefined)
const numericValue = computed(() => (hasValue.value ? Number(props.modelValue) : null))
const atMin = computed(() => (
  props.optionalClear
    ? !hasValue.value
    : numericValue.value !== null && numericValue.value <= props.min
))
const atMax = computed(() => numericValue.value !== null && numericValue.value >= props.max)

function clearValidity() {
  inputRef.value?.setCustomValidity('')
}

function clamp(value) {
  return Math.min(props.max, Math.max(props.min, value))
}

function step(delta) {
  if (props.disabled) return
  clearValidity()

  if (!hasValue.value || Number.isNaN(numericValue.value)) {
    emit('update:modelValue', clamp(props.defaultStart))
    return
  }

  if (delta < 0 && props.optionalClear && numericValue.value <= props.min) {
    emit('update:modelValue', '')
    stopHold()
    return
  }

  const next = Math.round((numericValue.value + delta) * 10) / 10
  emit('update:modelValue', clamp(next))
}

function stopHold() {
  if (holdDelayTimer !== null) {
    clearTimeout(holdDelayTimer)
    holdDelayTimer = null
  }
  if (holdRepeatTimer !== null) {
    clearInterval(holdRepeatTimer)
    holdRepeatTimer = null
  }
}

function startHold(delta, event) {
  if (props.disabled) return
  if (event.pointerType === 'mouse' && event.button !== 0) return

  stopHold()
  step(delta)
  holdDelayTimer = setTimeout(() => {
    holdRepeatTimer = setInterval(() => {
      if (props.disabled || (delta < 0 && atMin.value) || (delta > 0 && atMax.value)) {
        stopHold()
        return
      }
      step(delta)
    }, 65)
  }, 320)
}

onBeforeUnmount(stopHold)

function onInput(event) {
  clearValidity()
  const raw = event.target.value
  if (raw === '') {
    emit('update:modelValue', '')
    return
  }
  const parsed = Number(raw)
  emit('update:modelValue', Number.isNaN(parsed) ? raw : parsed)
}

function onBlur() {
  if (!hasValue.value || Number.isNaN(numericValue.value)) return
  const clamped = clamp(numericValue.value)
  if (clamped !== numericValue.value) {
    emit('update:modelValue', clamped)
  }
}

function onInvalid(event) {
  const input = event.target
  const { validity } = input
  if (validity.valueMissing) {
    input.setCustomValidity('Este campo es obligatorio.')
  } else if (validity.rangeUnderflow) {
    input.setCustomValidity(`${props.label} debe ser mayor o igual a ${props.min} ${props.unit}.`)
  } else if (validity.rangeOverflow) {
    input.setCustomValidity(`${props.label} debe ser menor o igual a ${props.max} ${props.unit}.`)
  } else if (validity.badInput) {
    input.setCustomValidity('Ingresá un número válido.')
  } else {
    input.setCustomValidity('')
  }
}
</script>

<template>
  <div class="forecast-stepper" :class="{ 'is-disabled': disabled }">
    <button
      type="button"
      class="forecast-stepper-btn"
      :aria-label="`Disminuir ${label.toLowerCase()}`"
      :disabled="disabled || atMin"
      @pointerdown="startHold(-1, $event)"
      @pointerup="stopHold"
      @pointercancel="stopHold"
      @pointerleave="stopHold"
      @keydown.enter.prevent="step(-1)"
      @keydown.space.prevent="step(-1)"
    >
      −
    </button>

    <div class="forecast-stepper-value">
      <input
        ref="inputRef"
        :value="modelValue"
        type="number"
        :min="min"
        :max="max"
        step="any"
        :placeholder="placeholder"
        :required="required"
        :disabled="disabled"
        @input="onInput"
        @blur="onBlur"
        @invalid="onInvalid"
      >
      <span class="forecast-stepper-unit">{{ unit }}</span>
    </div>

    <button
      type="button"
      class="forecast-stepper-btn"
      :aria-label="`Aumentar ${label.toLowerCase()}`"
      :disabled="disabled || atMax"
      @pointerdown="startHold(1, $event)"
      @pointerup="stopHold"
      @pointercancel="stopHold"
      @pointerleave="stopHold"
      @keydown.enter.prevent="step(1)"
      @keydown.space.prevent="step(1)"
    >
      +
    </button>
  </div>
</template>

<style scoped>
.forecast-stepper {
  display: grid;
  grid-template-columns: 2.75rem 1fr 2.75rem;
  align-items: stretch;
  min-height: 2.625rem;
  border: 1px solid #aebdc9;
  border-radius: 0.5rem;
  background: #ffffff;
  overflow: hidden;
  transition: border-color 0.15s ease, box-shadow 0.15s ease;
}

.forecast-stepper:focus-within {
  border-color: #153b5b;
  box-shadow: 0 0 0 3px rgb(21 59 91 / 16%);
}

.forecast-stepper.is-disabled {
  background: #f4f7fa;
  opacity: 0.75;
}

.forecast-stepper-btn {
  display: grid;
  place-items: center;
  border: 0;
  background: #edf3f8;
  color: #153b5b;
  font-size: 1.25rem;
  font-weight: 700;
  line-height: 1;
  cursor: pointer;
  user-select: none;
  transition: background-color 0.15s ease, color 0.15s ease;
}

.forecast-stepper-btn:hover:not(:disabled) {
  background: #dce8f3;
}

.forecast-stepper-btn:active:not(:disabled) {
  background: #153b5b;
  color: #ffffff;
}

.forecast-stepper-btn:disabled {
  color: #9bb0c1;
  background: #f4f7fa;
  cursor: not-allowed;
}

.forecast-stepper-value {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.25rem;
  padding: 0 0.5rem;
  border-inline: 1px solid #dce5ed;
}

.forecast-stepper-value input {
  width: 100%;
  min-width: 0;
  min-height: 2.5rem;
  padding: 0.35rem 0;
  border: 0;
  background: transparent;
  color: #153b5b;
  font-family: inherit;
  font-size: 1.0625rem;
  font-weight: 700;
  text-align: center;
  -moz-appearance: textfield;
  appearance: textfield;
}

.forecast-stepper-value input:focus {
  outline: none;
}

.forecast-stepper-value input::-webkit-outer-spin-button,
.forecast-stepper-value input::-webkit-inner-spin-button {
  -webkit-appearance: none;
  margin: 0;
}

.forecast-stepper-unit {
  flex-shrink: 0;
  color: #526474;
  font-size: 0.875rem;
  font-weight: 700;
}
</style>
