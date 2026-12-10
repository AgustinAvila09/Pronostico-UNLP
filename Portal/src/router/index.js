import { createRouter, createWebHistory } from 'vue-router'
import { useSessionStore } from '../stores/session'
import HomeView from '../views/HomeView.vue'
import NewsListView from '../views/NewsListView.vue'
import NewsDetailView from '../views/NewsDetailView.vue'
import { useNewsMocks } from '../newsApi.js'
import authRoutes from './routes/auth'
import accountRoutes from './routes/account'
import panelRoutes from './routes/panel'
import adminRoutes from './routes/admin'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: HomeView,
      meta: { title: 'Inicio' },
    },
    ...authRoutes,
    ...accountRoutes,
    ...panelRoutes,
    ...adminRoutes,
    {
      path: '/:pathMatch(.*)*',
      name: 'not-found',
      component: () => import('../views/NotFoundView.vue'),
      meta: { title: 'Página no encontrada' },
    },
    { path: '/noticias', name: 'news', component: NewsListView },
    { path: '/noticias/:id', name: 'news-detail', component: NewsDetailView },
    ...(import.meta.env.DEV && useNewsMocks ? [{
      path: '/dev/noticias/formulario/:id?',
      name: 'news-form-demo',
      component: () => import('../views/NewsFormDemoView.vue'),
    }, {
      path: '/dev/panel-noticias',
      component: () => import('../views/NewsPanelPreviewView.vue'),
    }] : []),
  ],
})

router.beforeEach(async (to) => {
  const session = useSessionStore()

  if (!session.initialized) {
    await session.initializeSession()
  }

  if (to.meta.requiresAuth && !session.isAuthenticated) {
    return {
      name: 'login',
      query: { redirect: to.fullPath },
    }
  }

  if (to.meta.guestOnly && session.isAuthenticated) {
    return { name: 'forecasts' }
  }

  if (to.meta.requiresAdmin && !session.isAdmin) {
    return { name: 'forecasts' }
  }
})

router.afterEach((to) => {
  document.title = to.meta.title
    ? `${to.meta.title} · Sistema Meteorológico FCAG`
    : 'Sistema Meteorológico FCAG'
})

export default router
