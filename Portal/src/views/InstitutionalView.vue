<script setup>
import { computed, ref } from 'vue'
import NewsHeader from './NewsHeader.vue'
import PortalFooter from './PortalFooter.vue'
import { usePortalContact } from '../portalContact.js'

const contact = usePortalContact()
const name = ref('')
const email = ref('')
const subject = ref('Consulta general')
const message = ref('')
const draftOpened = ref(false)
const mailto = computed(() => {
  const body = `${message.value.trim()}\r\n\r\n${name.value.trim()}\r\n${email.value.trim()}`
  return `${contact.value.emailHref}?subject=${encodeURIComponent(subject.value)}&body=${encodeURIComponent(body)}`
})

function openDraft() {
  if (!contact.value.emailHref) return
  draftOpened.value = true
  window.location.href = mailto.value
}
</script>

<template>
  <NewsHeader />
  <main class="institutional">
    <h1 class="portal-sr-only">Institucional</h1>
    <div class="institutional-grid">
      <section>
        <h2>Quiénes somos</h2>
        <div class="about-group">
          <p>Somos un equipo de docentes, investigadores y estudiantes de la
            <strong>Facultad de Ciencias Astronómicas y Geofísicas de la Universidad Nacional de La Plata</strong>.</p>
          <p>Elaboramos pronósticos y compartimos información meteorológica con la comunidad bonaerense.</p>
          <h3>Directores</h3>
          <ul>
            <li>Dr. Alejandro Godoy</li>
            <li>Lic. Horacio Sarochar</li>
          </ul>
        </div>
      </section>
      <section>
        <h2>Contacto</h2>
        <form @submit.prevent="openDraft" @input="draftOpened = false">
          <p>Consultas, charlas para escuelas o reportes meteorológicos.</p>
          <input v-model="name" aria-label="Nombre completo" placeholder="Tu nombre completo"
            autocomplete="name" required maxlength="100" pattern=".*\S.*" />
          <input v-model="email" aria-label="Correo electrónico" type="email" autocomplete="email"
            placeholder="Tu correo electrónico" maxlength="254" required />
          <select v-model="subject" aria-label="Motivo de contacto">
            <option>Consulta general</option>
            <option>Solicitar charla / taller</option>
            <option>Enviar un reporte</option>
          </select>
          <textarea v-model="message" rows="4" aria-label="Mensaje" placeholder="Escribí tu mensaje aquí…"
            required maxlength="1500" @input="$event.target.setCustomValidity($event.target.value.trim() ? '' : 'Escribí un mensaje.')" />
          <button type="submit" :disabled="!contact.emailHref">Enviar mensaje</button>
          <small role="status">
            <template v-if="contact.loading">Cargando datos de contacto…</template>
            <template v-else-if="contact.error">No pudimos cargar los datos de contacto. Probá de nuevo más tarde.</template>
            <template v-else-if="contact.email">
              {{ draftOpened ? 'Confirmá el envío en tu aplicación de correo. Si no se abrió, escribinos a' : 'Se abrirá tu aplicación de correo para escribir a' }}
              <a :href="contact.emailHref">{{ contact.email }}</a>
            </template>
            <template v-else>Por el momento no hay un correo de contacto disponible.</template>
          </small>
          <div v-if="contact.instagramUrl || contact.youtubeUrl" class="contact-networks">
            <a v-if="contact.instagramUrl" :href="contact.instagramUrl"><span class="portal-instagram-mark" aria-hidden="true"></span>Instagram</a>
            <a v-if="contact.youtubeUrl" :href="contact.youtubeUrl"><span class="portal-youtube-mark" aria-hidden="true"></span>YouTube</a>
          </div>
        </form>
      </section>
    </div>
  </main>
  <PortalFooter :contact="contact" />
</template>

<style scoped>
.institutional {
  min-height: calc(100vh - 4rem);
  padding: 1.75rem;
  background: linear-gradient(#eef2f7, #e5eef7 55%, #dbe7f2);
  font-family: 'Portal Inter', sans-serif;
  color: #1e293b;
}
.institutional-grid {
  max-width: 75rem;
  margin: auto;
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 1.125rem;
}
section { min-width: 0; }
h2 {
  margin: 0 0 .32rem;
  padding: .62rem .9rem;
  border-left: 4px solid #6ba4d6;
  background: linear-gradient(90deg, #6ba4d638, transparent 85%);
  border-radius: .375rem;
  color: #003f6b;
  font: 900 1.6rem 'Montserrat Plate', sans-serif;
}
h3 { font-size: 1rem; color: #003f6b; margin: 1.5rem 0 .5rem; }
.about-group, form {
  background: white;
  padding: 1.65rem;
  border: 1px solid #dde4ed;
  border-radius: .75rem;
}
.about-group { line-height: 1.65; }
p, ul { margin: 0; }
p + p { margin-top: .75rem; }
ul { padding-left: 1.25rem; line-height: 1.85; color: #52647c; }
form { display: grid; grid-template-columns: minmax(0, 1fr); gap: .75rem; color: #52647c; font-size: .9rem; }
input, textarea, select {
  width: 100%;
  min-width: 0;
  border: 1px solid #cbd5e1;
  border-radius: .5rem;
  font: inherit;
  font-size: .95rem;
  background: white;
  padding: .7rem;
  resize: vertical;
}
button {
  font: inherit;
  font-weight: 800;
  cursor: pointer;
  background: #003f6b;
  color: white;
  border: 0;
  padding: .85rem;
  border-radius: .5rem;
}
small { text-align: center; line-height: 1.5; overflow-wrap: anywhere; }
small a { color: #005a99; }
.contact-networks { display: flex; justify-content: center; flex-wrap: wrap; gap: .65rem; }
.contact-networks a {
  display: inline-flex;
  align-items: center;
  gap: .5rem;
  padding: .6rem 1.1rem;
  border-radius: 2rem;
  color: #1e293b;
  background: #eef2f7;
  font-weight: 700;
  text-decoration: none;
}
.contact-networks a:hover { background: #dbe7f2; }
button:hover:not(:disabled) { background: #005a99; }
button:disabled { opacity: .6; cursor: not-allowed; }
@media (max-width: 56.25rem) {
  .institutional { padding: 1rem; }
  .institutional-grid { grid-template-columns: 1fr; }
  form, .about-group { padding: 1rem; }
}
</style>
