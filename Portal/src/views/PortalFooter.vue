<script setup>
defineProps({
  contact: { type: Object, required: true },
})
</script>

<template>
  <footer id="institucional" class="portal-footer">
    <div>
      <p class="portal-footer-title">Facultad de Ciencias Astronómicas y Geofísicas</p>
      <a v-if="contact.email" :href="contact.emailHref">
        {{ contact.email }}
      </a>
    </div>
    <ul v-if="contact.instagramUrl || contact.youtubeUrl" class="portal-social-links" aria-label="Redes sociales">
      <li v-if="contact.instagramUrl">
        <a :href="contact.instagramUrl">
          <span class="portal-social-icon" aria-hidden="true"><span class="portal-instagram-mark"></span></span>
          Instagram
        </a>
      </li>
      <li v-if="contact.youtubeUrl">
        <a :href="contact.youtubeUrl">
          <span class="portal-social-icon" aria-hidden="true"><span class="portal-youtube-mark"></span></span>
          YouTube
        </a>
      </li>
    </ul>
  </footer>
</template>
