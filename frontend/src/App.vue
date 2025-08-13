<template>
  <div id="app">
    <nav>
      <router-link to="/">Главная | </router-link>
      <router-link v-if="!isAuthenticated" to="/login">Логин | </router-link>
      <router-link to="/users">Пользователи | </router-link>
      <router-link to="/feed">Лента</router-link>
      <button v-if="isAuthenticated" @click="logout" style="float: right; margin-right: 20px;">Logout</button>  <!-- Кнопка в углу -->
    </nav>
    <router-view />
  </div>
</template>

<script>
import { useAuthStore } from './stores/auth';
import { computed } from 'vue';

export default {
  name: 'App',
  setup() {
    const authStore = useAuthStore();
    console.log(authStore.isAuthenticated);
    const isAuthenticated = computed(() => {
      console.log('Computed isAuthenticated:', authStore.isAuthenticated); // Для отладки
      return authStore.isAuthenticated;
    });
    return {
      isAuthenticated: isAuthenticated,
      logout: authStore.logout  // Метод логаута
    };
  }
};
</script>

<style>
#app {
  font-family: Avenir, Helvetica, Arial, sans-serif;
  text-align: center;
  color: #2c3e50;
  margin-top: 60px;
}
nav {
  padding: 30px;
}
button {
  background-color: #f44336;
  color: white;
  border: none;
  padding: 8px 16px;
  cursor: pointer;
}
button:hover {
  background-color: #d32f2f;
}
</style>