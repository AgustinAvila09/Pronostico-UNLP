<script setup>
import { ref } from 'vue'
import { getDemoNews, updateDemoNewsFlags } from '../newsDrafts.js'
import { useNewsMocks } from '../newsApi.js'
import { useSessionStore } from '../stores/session.js'

const props = defineProps({ item: { type: Object, required: true } })
const session = useSessionStore()
const dialog = ref(null)
const currentPinned = ref(null)

function askToChangePinned() {
  const pinned = getDemoNews().find(item => item.pinned)
  if (pinned) {
    currentPinned.value = pinned
    dialog.value.showModal()
    return
  }
  updateDemoNewsFlags(props.item.id, { pinned: true })
}

function confirmPinnedChange() {
  const pinned = getDemoNews().find(item => item.pinned)
  if (pinned && pinned.id !== currentPinned.value?.id) {
    currentPinned.value = pinned
    return
  }
  dialog.value.close()
  updateDemoNewsFlags(props.item.id, { pinned: !props.item.pinned })
}
</script>

<template>
  <div v-if="useNewsMocks && session.user?.newsDemo === true" class="news-demo-actions">
    <button type="button" class="news-outline" @click="updateDemoNewsFlags(item.id, { featured: !item.featured })">
      {{ item.featured ? 'Desmarcar destacada' : 'Marcar destacada' }}
    </button>
    <button v-if="session.isAdmin" type="button" class="news-outline" @click="askToChangePinned">
      {{ item.pinned ? 'Desfijar' : 'Fijar' }}
    </button>
    <dialog v-if="session.isAdmin" ref="dialog" class="news-demo-confirm" :aria-label="item.pinned ? 'Desfijar noticia' : 'Fijar noticia'">
      <h2>{{ item.pinned ? 'Desfijar noticia' : 'Fijar noticia' }}</h2>
      <p v-if="item.pinned">La noticia dejará de mostrarse en el banner fijo del portal.</p>
      <p v-else>«{{ currentPinned?.title }}» ya está fijada. Al confirmar, la nueva ocupará su lugar.</p>
      <div class="news-form-actions">
        <button type="button" class="news-outline" autofocus @click="dialog.close()">Cancelar</button>
        <button type="button" class="news-confirm-button" @click="confirmPinnedChange">Confirmar</button>
      </div>
    </dialog>
  </div>
</template>
