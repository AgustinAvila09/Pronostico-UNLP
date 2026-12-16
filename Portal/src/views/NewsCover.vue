<script setup>
defineProps({ featured: Boolean, pinned: Boolean, src: String })
</script>

<template>
  <div class="news-cover" :class="{ 'news-cover-photo': src, 'news-cover-pinned': pinned }">
    <img v-if="src" :src="src" alt="" loading="lazy" />
    <span v-else class="news-cover-label">Imagen de portada · 800 × 800</span>
    <div v-if="featured || pinned" class="news-tags">
      <span v-if="featured">★ Destacada</span>
      <span v-if="pinned">Fija</span>
    </div>
  </div>
</template>
