const forecastExamples = [
  {
    id: 'mock-1',
    publicationAt: '2026-11-11T07:45:00-03:00',
    createdAt: '2026-11-10T18:20:00-03:00',
    forecaster: 'Jeronimo',
    city: 'La Plata',
    published: true,
  },
  {
    id: 'mock-2',
    publicationAt: '2026-11-12T07:45:00-03:00',
    createdAt: '2026-11-11T09:02:00-03:00',
    forecaster: 'Lisandro',
    city: 'Tandil',
    published: false,
  },
  {
    id: 'mock-3',
    publicationAt: '2026-11-12T12:00:00-03:00',
    createdAt: '2026-11-11T10:41:00-03:00',
    forecaster: 'Mauricio',
    city: 'Mar del Plata',
    published: false,
  },
  {
    id: 'mock-4',
    publicationAt: '2026-11-13T07:45:00-03:00',
    createdAt: '2026-11-11T11:15:00-03:00',
    forecaster: 'Lisandro',
    city: 'Bahía Blanca',
    published: false,
  },
]

export async function listMockForecasts() {
  return forecastExamples.map((forecast) => ({ ...forecast }))
}
