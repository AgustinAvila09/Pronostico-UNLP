export default [
  {
    path: '/login',
    name: 'login',
    component: () => import('../../views/auth/LoginView.vue'),
    meta: { guestOnly: true, title: 'Iniciar sesión' },
  },
  {
    path: '/recuperar-contrasena',
    name: 'password-recovery',
    component: () => import('../../views/auth/PasswordRecoveryView.vue'),
    meta: { guestOnly: true, title: 'Recuperar contraseña' },
  },
]
