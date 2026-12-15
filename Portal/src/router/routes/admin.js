export default [
  {
    path: '/administracion',
    component: () => import('../../layouts/PrivateLayout.vue'),
    meta: { requiresAuth: true, requiresAdmin: true },
    children: [
      {
        path: 'pronosticadores',
        name: 'admin-forecasters',
        component: () => import('../../views/admin/ForecastersView.vue'),
        meta: { title: 'Pronosticadores' },
      },
      {
        path: 'ciudades',
        name: 'admin-cities',
        component: () => import('../../views/admin/CitiesView.vue'),
        meta: { title: 'Ciudades' },
      },
      {
        path: 'institucional',
        name: 'admin-institutional',
        component: () => import('../../views/admin/InstitutionalView.vue'),
        meta: { requiresAuth: true, requiresAdmin: false, title: 'Datos institucionales' },
      },
    ],
  },
]
