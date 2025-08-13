import { createRouter, createWebHistory } from 'vue-router';
import AppHome from '../components/HomeView.vue';
import AppLogin from '../components/LoginView.vue';
import axios from 'axios';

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
  if (to.path === '/login') {
    next();
    return;
  }
  try {
    const response = await axios.get('check-auth/');
    const isAuthenticated = response.data.isAuthenticated;
    if (isAuthenticated) {
      next();
    } else {
      next('/login');
    }
  } catch (error) {
    console.error('Auth check error:', error);
    next('/login');
  }
});

export default router;