<template>
  <div>
    <h2>Login</h2>
    <form @submit.prevent="login">
      <input v-model="username" placeholder="Username" required />
      <input v-model="password" type="password" placeholder="Password" required />
      <button type="submit">Login</button>
    </form>
    <p v-if="error" style="color: red;">{{ error }}</p>
  </div>
</template>

<script>
import axios from 'axios';
import { useAuthStore } from '@/stores/auth';  // Добавьте

export default {
  name: 'AppLogin',
  data() {
    return {
      username: '',
      password: '',
      error: ''
    };
  },
  methods: {
    async login() {
      this.error = '';
      const authStore = useAuthStore();  // Получаем store
      try {
        await axios.get('get-csrf/');
        const response = await axios.post('/users/login/', {
          username: this.username,
          password: this.password
        });
        if (response.status === 200) {
          authStore.isAuthenticated = true;  // Обновляем статус после успеха
          this.$router.push('/');
        }
      } catch (error) {
        if (error.response && error.response.status === 400) {
          this.error = error.response.data.error || 'Invalid credentials';
        } else {
          this.error = 'An error occurred during login';
        }
        console.error('Login error:', error);
      }
    }
  }
};
</script>

<style scoped>
div {
  max-width: 400px;
  margin: 0 auto;
}

input, button {
  display: block;
  margin: 10px auto;
}
</style>