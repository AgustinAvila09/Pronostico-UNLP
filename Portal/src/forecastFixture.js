export const forecastCities = [
  { id: 'la-plata', name: 'La Plata', latitude: -34.92135, longitude: -57.95450 },
  { id: 'tandil', name: 'Tandil', latitude: -37.32870, longitude: -59.13690 },
  { id: 'junin', name: 'Junín', latitude: -34.59394, longitude: -60.94643 },
]

export const sampleForecasts = {
  'la-plata': {
    issuedAt: '07:45',
    updatedAt: '10:47',
    days: [
      {
        label: 'Hoy — Miércoles', date: '2026-11-11', min: 18, max: 28, suburban: { min: 17, max: 26 },
        periods: [
          { label: 'Mañana', icon: '⛅', sky: 'Algo nublado', temperature: 24, wind: 'Leves del noreste' },
          { label: 'Tarde', icon: '🌤️', sky: 'Algo nublado', temperature: 28, wind: 'Leves del sur' },
          { label: 'Noche', icon: '🌙', sky: 'Ligeramente nublado', temperature: 22, wind: 'Leves del noroeste' },
        ],
      },
      {
        label: 'Mañana — Jueves', date: '2026-11-12', min: 19, max: 30, suburban: { min: 18, max: 28 },
        periods: [
          { label: 'Madrugada', icon: '🌙', sky: 'Despejado', temperature: 19, wind: 'Leves del sudeste' },
          { label: 'Mañana', icon: '☀️', sky: 'Despejado', temperature: 24, wind: 'Leves del noreste' },
          { label: 'Tarde', icon: '☀️', sky: 'Despejado', temperature: 30, wind: 'Leves del oeste' },
          { label: 'Noche', icon: '🌙', sky: 'Despejado', temperature: 22, wind: 'Leves del oeste', gusts: 35 },
        ],
      },
      {
        label: 'Viernes', date: '2026-11-13', min: 20, max: 28, suburban: { min: 20, max: 28 },
        periods: [
          { label: 'Madrugada / Mañana', icon: '☀️', sky: 'Despejado', wind: 'Leves del noreste' },
          { label: 'Tarde / Noche', icon: '🌤️', sky: 'Ligeramente nublado', wind: 'Leves del oeste', gusts: 35 },
        ],
      },
      {
        label: 'Sábado', date: '2026-11-14', min: 21, max: 27, suburban: { min: 17, max: 25 },
        periods: [
          { label: 'Madrugada / Mañana', icon: '⛈️', sky: 'Lluvias y tormentas', wind: 'Leves del noroeste', precipitation: '40 a 70 %' },
          { label: 'Tarde / Noche', icon: '🌧️', sky: 'Lluvias aisladas', wind: 'Leves del sudeste', precipitation: '10 a 40 %' },
        ],
      },
    ],
  },
  tandil: {
    issuedAt: '08:15',
    updatedAt: '10:20',
    days: [
      {
        label: 'Hoy — Miércoles', date: '2026-11-11', min: 11, max: 22,
        periods: [
          { label: 'Mañana', icon: '☁️', sky: 'Cubierto', temperature: 14, wind: 'Leves del sur' },
          { label: 'Tarde', icon: '🌧️', sky: 'Lluvias aisladas', temperature: 22, wind: 'Moderados del sudeste', precipitation: '10 a 40 %' },
          { label: 'Noche', icon: '☁️', sky: 'Cubierto', temperature: 16, wind: 'Leves del este' },
        ],
      },
      {
        label: 'Mañana — Jueves', date: '2026-11-12', min: 12, max: 25,
        periods: [
          { label: 'Madrugada', icon: '🌙', sky: 'Despejado', temperature: 12, wind: 'Leves del este' },
          { label: 'Mañana', icon: '⛅', sky: 'Algo nublado', temperature: 17, wind: 'Leves del noreste' },
          { label: 'Tarde', icon: '☀️', sky: 'Despejado', temperature: 25, wind: 'Leves del norte' },
          { label: 'Noche', icon: '🌙', sky: 'Despejado', temperature: 18, wind: 'Leves del norte' },
        ],
      },
      {
        label: 'Viernes', date: '2026-11-13', min: 13, max: 26,
        periods: [
          { label: 'Madrugada / Mañana', icon: '☀️', sky: 'Despejado', wind: 'Leves del norte' },
          { label: 'Tarde / Noche', icon: '⛅', sky: 'Algo nublado', wind: 'Leves del noreste' },
        ],
      },
      {
        label: 'Sábado', date: '2026-11-14', min: 15, max: 23,
        periods: [
          { label: 'Madrugada / Mañana', icon: '☁️', sky: 'Cubierto', wind: 'Leves del sudeste' },
          { label: 'Tarde / Noche', icon: '🌧️', sky: 'Lluvias aisladas', wind: 'Moderados del este', precipitation: '10 a 40 %' },
        ],
      },
    ],
  },
}
