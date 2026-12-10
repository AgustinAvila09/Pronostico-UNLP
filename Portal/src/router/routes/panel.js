import { useNewsMocks } from '../../newsApi.js'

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
      ...(import.meta.env.DEV && useNewsMocks ? [
        {
          path: 'noticias',
          name: 'panel-news',
          component: () => import('../../views/NewsPanelListView.vue'),
          meta: { title: 'Gestión de noticias' },
        },
        {
          path: 'noticias/nueva',
          name: 'panel-news-create',
          component: () => import('../../views/NewsFormDemoView.vue'),
          meta: { title: 'Crear noticia' },
        },
        {
          path: 'noticias/:id/editar',
          name: 'panel-news-edit',
          component: () => import('../../views/NewsFormDemoView.vue'),
          meta: { title: 'Editar noticia' },
        },
      ] : []),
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
