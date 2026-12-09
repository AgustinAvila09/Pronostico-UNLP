export default [
  {
    path: '/panel',
    component: () => import('../../layouts/PrivateLayout.vue'),
    meta: { requiresAuth: true },
    children: [
      {
        path: '',
        redirect: { name: 'forecasts' },
      },
      {
        path: 'pronosticos',
        name: 'forecasts',
        component: () => import('../../views/panel/ForecastListView.vue'),
        meta: { title: 'Pronósticos' },
      },
      {
        path: 'pronosticos/nuevo',
        name: 'forecast-create',
        component: () => import('../../views/panel/ForecastFormView.vue'),
        meta: { title: 'Cargar pronóstico' },
      },
      {
        path: 'pronosticos/:id/editar',
        name: 'forecast-edit',
        component: () => import('../../views/panel/ForecastFormView.vue'),
        props: true,
        meta: { title: 'Editar pronóstico' },
      },
      {
        path: 'pronosticos/:id/preview',
        name: 'forecast-preview',
        component: () => import('../../views/panel/ForecastPreviewView.vue'),
        props: true,
        meta: { title: 'Previsualizar pronóstico' },
      },
    ],
  },
]
