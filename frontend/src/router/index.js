import { createRouter, createWebHistory } from 'vue-router';
import AppHome from '../components/HomeView.vue';
import AppLogin from '../components/LoginView.vue';
import UserDetailView from '../components/UserDetailView.vue';
import UserSearchView from '../components/UserSearchView.vue';
import FeedView from '../components/FeedView.vue';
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
  },
  {
    path: '/users',
    name: 'UserSearchView',
    component: UserSearchView
  },
  {
    path: '/friends',
    name: 'FriendsView',
    component: UserSearchView
  },
  {
    path: '/users/:id',
    name: 'UserDetailView',
    component: UserDetailView
  },
  {
    path: '/feed',
    name: 'FeedView',
    component: FeedView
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