export default [
  {
    path: '/perfil',
    component: () => import('../../layouts/PrivateLayout.vue'),
    meta: { requiresAuth: true },
    children: [
      {
        path: '',
        name: 'profile',
        component: () => import('../../views/account/ProfileView.vue'),
        meta: { title: 'Mi perfil' },
      },
      {
        path: 'editar',
        name: 'profile-edit',
        component: () => import('../../views/account/ProfileEditView.vue'),
        meta: { title: 'Editar perfil' },
      },
      {
        path: 'contrasena',
        name: 'password-change',
        component: () => import('../../views/account/PasswordChangeView.vue'),
        meta: { title: 'Cambiar contraseña' },
      },
    ],
  },
]
