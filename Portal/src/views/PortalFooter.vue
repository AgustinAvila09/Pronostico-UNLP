<script setup>
import { computed } from 'vue'

const props = defineProps({
  email: { type: String, default: '' },
  instagramUrl: { type: String, default: '' },
  youtubeUrl: { type: String, default: '' },
})

const contactEmail = computed(() => {
  const email = props.email?.trim()
  return email && /^[^\s@?#]+@[^\s@?#]+$/.test(email) ? email : ''
})

function getHttpsUrl(value) {
  if (!value) return ''
  try {
    const url = new URL(value)
    return url.protocol === 'https:' && !url.username && !url.password ? url.href : ''
  } catch {
    return ''
  }
}

const instagram = computed(() => getHttpsUrl(props.instagramUrl))
const youtube = computed(() => getHttpsUrl(props.youtubeUrl))
</script>

<template>
  <footer id="institucional" class="portal-footer">
    <div>
      <p class="portal-footer-title">Facultad de Ciencias Astronómicas y Geofísicas</p>
      <a v-if="contactEmail" :href="'mailto:' + encodeURIComponent(contactEmail).replace('%40', '@')">
        {{ contactEmail }}
      </a>
    </div>
    <ul v-if="instagram || youtube" class="portal-social-links" aria-label="Redes sociales">
      <li v-if="instagram">
        <a :href="instagram">
          <span class="portal-social-icon" aria-hidden="true"><span class="portal-instagram-mark"></span></span>
          Instagram
        </a>
      </li>
      <li v-if="youtube">
        <a :href="youtube">
          <span class="portal-social-icon" aria-hidden="true"><span class="portal-youtube-mark"></span></span>
          YouTube
        </a>
      </li>
    </ul>
  </footer>
</template>
