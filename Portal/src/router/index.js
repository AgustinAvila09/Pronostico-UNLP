import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'
import NewsListView from '../views/NewsListView.vue'
import NewsDetailView from '../views/NewsDetailView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: HomeView,
    },
    { path: '/noticias', name: 'news', component: NewsListView },
    { path: '/noticias/:id', name: 'news-detail', component: NewsDetailView },
    ...(import.meta.env.DEV ? [{
      path: '/dev/noticias/formulario/:id?',
      name: 'news-form-demo',
      component: () => import('../views/NewsFormDemoView.vue'),
    }] : []),
  ],
})

export default router
