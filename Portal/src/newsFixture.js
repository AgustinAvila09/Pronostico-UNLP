const topics = [
  'Cómo leer un pronóstico',
  'Qué significa la probabilidad de lluvia',
  'Cómo se mide la temperatura',
  'Qué son las ráfagas de viento',
  'Cómo se forma la niebla',
  'Cómo se observan las nubes',
  'Diferencias entre lluvia y llovizna',
  'Cómo se mide la presión atmosférica',
  'Qué indica la dirección del viento',
  'Qué es la humedad relativa',
  'Cómo se registra la precipitación',
  'Qué distingue al tiempo del clima',
  'Por qué cambia la temperatura durante el día',
  'Cómo se interpreta una imagen satelital',
  'Qué indica la visibilidad',
  'Para qué sirven las estaciones meteorológicas',
]

const formatter = new Intl.DateTimeFormat('es-AR', {
  dateStyle: 'long',
  timeStyle: 'short',
  timeZone: 'America/Argentina/Buenos_Aires',
})

export const news = topics.map((title, index) => ({
  id: String(index + 1),
  title,
  author: 'Grupo de Pronóstico',
  date: new Date(Date.UTC(2026, 11, 8 - index, 12)).toISOString(),
  body: `Contenido de prueba para la nota «${title}». Esta publicación simula una entrada del portal de noticias.`,
  featured: index === 0 || index === 2,
  pinned: index === 1,
  gallery: index === 0 ? [
    { url: '/demo/pluviometro.jpg', alt: 'Pluviómetro en una estación meteorológica' },
    { url: '/demo/nubes-de-lluvia.jpg', alt: 'Nubes de lluvia sobre una llanura' },
    { url: '/demo/registro-de-lluvia.jpg', alt: 'Cuaderno de observación junto a una ventana con lluvia' },
  ] : [],
  cover: index === 0 ? '/demo/estacion-meteorologica.jpg' : index === 1 ? '/demo/nubes-de-lluvia.jpg' : null,
  closing: index === 0 ? 'Los registros de una estación se usan para describir las condiciones meteorológicas de un lugar y seguir su evolución.' : '',
  updatedBy: index === 0 ? 'Equipo de Pronóstico' : null,
  updatedAt: index === 0 ? '2026-12-08T16:00:00Z' : null,
}))

news[1].gallery = [
  { url: '/demo/pluviometro.jpg', alt: 'Pluviómetro en una estación meteorológica' },
  { url: '/demo/estacion-meteorologica.jpg', alt: 'Estación meteorológica en un campo' },
  { url: '/demo/nubes-de-lluvia.jpg', alt: 'Nubes de lluvia sobre una llanura' },
  { url: '/demo/registro-de-lluvia.jpg', alt: 'Cuaderno de observación junto a una ventana con lluvia' },
]

export function formatNewsDate(date) {
  return formatter.format(new Date(date))
}

const graphemes = new Intl.Segmenter('es', { granularity: 'grapheme' })

export function summarizeNews(body, maxLength) {
  const text = body.trim().replace(/\s+/gu, ' ')
  if (text.length <= maxLength) return text
  // Reservamos el último carácter para los puntos suspensivos solo si sobra texto.
  let count = 0
  let cut = 0
  for (const { index } of graphemes.segment(text)) {
    if (++count === maxLength) cut = index
    if (count > maxLength) return text.slice(0, cut).trimEnd() + '…'
  }
  return text
}
