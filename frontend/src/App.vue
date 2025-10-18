<template>
  <div id="app">
    <!-- Если пользователь не авторизован, показываем простую страницу логина -->
    <div v-if="!isAuthenticated">
      <router-view />
    </div>
    
    <!-- Если пользователь авторизован, показываем лейаут ВК -->
    <VKLayout v-else>
      <router-view />
    </VKLayout>
  </div>
</template>

<script>
import { useAuthStore } from './stores/auth';
import { computed } from 'vue';
import VKLayout from './components/VKLayout.vue';

export default {
  name: 'App',
  components: {
    VKLayout
  },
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
/* Глобальные стили для приложения */
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
  background-color: #F7F8FA;
  color: #2C3E50;
  line-height: 1.6;
}

#app {
  min-height: 100vh;
}

/* Стили для страниц без авторизации */
#app > div:first-child {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: white;
}

/* Утилитарные классы */
.text-center {
  text-align: center;
}

.mb-4 {
  margin-bottom: 1rem;
}

.mt-4 {
  margin-top: 1rem;
}

.p-4 {
  padding: 1rem;
}

/* Стили для форм */
.form-group {
  margin-bottom: 1rem;
}

.form-label {
  display: block;
  margin-bottom: 0.5rem;
  font-weight: 500;
  color: #2C3E50;
}

.form-input {
  width: 100%;
  padding: 0.75rem;
  border: 1px solid #E1E5E9;
  border-radius: 6px;
  font-size: 14px;
  transition: border-color 0.2s;
}

.form-input:focus {
  outline: none;
  border-color: #4A76A8;
  box-shadow: 0 0 0 3px rgba(74, 118, 168, 0.1);
}

.btn {
  display: inline-block;
  padding: 0.75rem 1.5rem;
  border: none;
  border-radius: 6px;
  font-size: 14px;
  font-weight: 500;
  text-decoration: none;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-primary {
  background-color: #4A76A8;
  color: white;
}

.btn-primary:hover {
  background-color: #2C5282;
}

.btn-secondary {
  background-color: #E1E5E9;
  color: #2C3E50;
}

.btn-secondary:hover {
  background-color: #CBD5E0;
}
</style>