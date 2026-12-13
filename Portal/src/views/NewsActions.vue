<script setup>
import { computed, ref } from 'vue'
import { getDemoNews, updateDemoNewsFlags } from '../newsDrafts.js'
import { changeNews, useNewsMocks } from '../newsApi.js'
import { useSessionStore } from '../stores/session.js'

const props = defineProps({ item: { type: Object, required: true }, allowDelete: Boolean })
const emit = defineEmits(['changed'])
const session = useSessionStore()
const dialog = ref(null)
const pending = ref(null)
const busy = ref(false)
const error = ref('')
const isAdmin = computed(() => useNewsMocks ? session.isAdmin : session.user?.role === 'ADMIN')
const canManage = computed(() => useNewsMocks ? session.user?.newsDemo === true
  : isAdmin.value || session.user?.role === 'PRONOSTICADOR')
const labels = { pin: 'Fijar noticia', unpin: 'Desfijar noticia', delete: 'Eliminar noticia' }

function openConfirmation(action, pinned = null) {
  error.value = ''
  pending.value = { action, pinned }
  if (!dialog.value.open) dialog.value.showModal()
}

function askToChangePinned() {
  if (props.item.pinned) return openConfirmation('unpin')
  if (useNewsMocks) {
    const pinned = getDemoNews().find(item => item.pinned)
    if (pinned) return openConfirmation('pin', pinned)
  }
  return apply('pinned', { pinned: true })
}

function confirm() {
  const { action, pinned } = pending.value
  if (action === 'delete') return apply('delete')
  if (action === 'unpin') return apply('pinned', { pinned: false })
  if (useNewsMocks) {
    const current = getDemoNews().find(item => item.pinned)
    if (current && current.id !== pinned?.id) return openConfirmation('pin', current)
  }
  return apply('pinned', { pinned: true, ...(pinned?.id != null ? { replace_pinned_id: pinned.id } : {}) })
}

async function apply(action, payload) {
  if (busy.value) return
  error.value = ''
  busy.value = true
  try {
    if (useNewsMocks) {
      updateDemoNewsFlags(props.item.id, { [action]: payload[action] })
    } else {
      const { conflict } = await changeNews(props.item.id, action, session.user?.csrf_token, payload)
      if (conflict) {
        openConfirmation('pin', { id: conflict.pinned_id, title: conflict.pinned_title })
        return
      }
    }
    if (dialog.value?.open) dialog.value.close()
    if (!useNewsMocks) emit('changed')
  } catch (failure) {
    error.value = failure.message
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <div v-if="canManage" class="news-demo-actions">
    <button type="button" :class="allowDelete ? 'news-back' : 'news-outline'"
      :disabled="busy" @click="apply('featured', { featured: !item.featured })">
      {{ item.featured ? 'Desmarcar destacada' : 'Marcar destacada' }}
    </button>
    <button v-if="isAdmin" type="button" class="news-outline" :disabled="busy" @click="askToChangePinned">
      {{ item.pinned ? 'Desfijar' : 'Fijar' }}
    </button>
    <button v-if="allowDelete && !useNewsMocks" type="button" class="news-confirm-button"
      :disabled="busy" @click="openConfirmation('delete')">Eliminar</button>
    <p v-if="error && !pending" role="alert">{{ error }}</p>
    <dialog ref="dialog" class="news-demo-confirm" :aria-label="labels[pending?.action]"
      @cancel="busy && $event.preventDefault()" @close="pending = null">
      <h2>{{ labels[pending?.action] }}</h2>
      <p v-if="pending?.action === 'delete'">«{{ item.title }}» se eliminará de forma definitiva.</p>
      <p v-else-if="pending?.action === 'unpin'">La noticia dejará de mostrarse en el banner fijo del portal.</p>
      <p v-else-if="pending?.pinned?.title">«{{ pending.pinned.title }}» ya está fijada. Al confirmar, la nueva ocupará su lugar.</p>
      <p v-else>La noticia fija cambió. Confirmá si querés fijar «{{ item.title }}».</p>
      <p v-if="error" role="alert">{{ error }}</p>
      <div class="news-form-actions">
        <button type="button" class="news-back" :disabled="busy" autofocus @click="dialog.close()">Cancelar</button>
        <button type="button" :class="pending?.action === 'delete' ? 'news-confirm-button' : 'news-back news-confirm-positive'"
          :disabled="busy" @click="confirm">Confirmar</button>
      </div>
    </dialog>
  </div>
</template>
