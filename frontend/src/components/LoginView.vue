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
      try {
        await axios.get('get-csrf/');
        const response = await axios.post('/users/login/', {
          username: this.username,
          password: this.password
        });
        // Обработка успешного ответа
        if (response.status === 200) {
          console.log('Login successful:', response.data.message);
          this.$router.push('/');
        } else {
          // Неожиданный статус (хотя сервер возвращает 200 или 400)
          this.error = 'Unexpected response from server';
        }
      } catch (error) {
        // Обработка ошибок (включая 400 от сервера)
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