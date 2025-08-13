import { createRouter, createWebHistory } from 'vue-router';
import AppHome from '../components/HomeView.vue';
import AppLogin from '../components/LoginView.vue';
import { useAuthStore } from '@/stores/auth';

const routes = [
  {
    path: '/',
    name: 'AppHome',
    component: AppHome
  },
  {
    path: '/login',
    name: 'AppLogin',
    component: AppLogin
  }
];

const router = createRouter({
  history: createWebHistory(),
  routes
});

router.beforeEach(async (to, from, next) => {
  const authStore = useAuthStore();
  await authStore.checkAuth();

  if (to.path === '/login') {
    next();
    return;
  }

  if (authStore.isAuthenticated) {
    next();
  } else {
    next('/login');
  }
});

export default router;