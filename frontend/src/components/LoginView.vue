<template>
  <div class="login-container">
    <div class="login-card">
      <!-- Логотип ВК -->
      <div class="login-logo">
        <div class="login-logo-icon">В</div>
        <span class="login-logo-text">контакте</span>
      </div>
      
      <h2 class="login-title">Вход в систему</h2>
      
      <form @submit.prevent="login" class="login-form">
        <div class="form-group">
          <label class="form-label">Имя пользователя</label>
          <input 
            v-model="username" 
            type="text"
            class="form-input"
            placeholder="Введите имя пользователя" 
            required 
          />
        </div>
        
        <div class="form-group">
          <label class="form-label">Пароль</label>
          <input 
            v-model="password" 
            type="password"
            class="form-input"
            placeholder="Введите пароль" 
            required 
          />
        </div>
        
        <button type="submit" class="btn btn-primary login-btn">
          Войти
        </button>
      </form>
      
      <p v-if="error" class="error-message">{{ error }}</p>
    </div>
  </div>
</template>

<script>
import apiClient from '@/api/client';
import { useAuthStore } from '@/stores/auth';
import { useToastStore } from '@/stores/toast';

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
      const authStore = useAuthStore();
      try {
        await apiClient.get('get-csrf/');
        const response = await apiClient.post('users/login/', {
          username: this.username,
          password: this.password
        });
        if (response.status === 200) {
          authStore.isAuthenticated = true;
          this.$router.push('/');
        }
      } catch (error) {
        if (error.response && error.response.status === 400) {
          this.error = error.response.data.error || 'Неверные учётные данные';
        } else {
          this.error = 'Ошибка при входе. Попробуйте ещё раз.';
        }
        useToastStore().error(this.error);
      }
    }
  }
};
</script>

<style scoped>
.login-container {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #4A76A8 0%, #2C5282 100%);
  padding: 20px;
}

.login-card {
  background: white;
  border-radius: 12px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
  padding: 40px;
  width: 100%;
  max-width: 400px;
  text-align: center;
}

.login-logo {
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 30px;
}

.login-logo-icon {
  width: 48px;
  height: 48px;
  background-color: #4A76A8;
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
  font-size: 24px;
  margin-right: 12px;
  border-radius: 8px;
}

.login-logo-text {
  color: #4A76A8;
  font-size: 24px;
  font-weight: 600;
}

.login-title {
  color: #2C3E50;
  margin-bottom: 30px;
  font-size: 24px;
  font-weight: 500;
}

.login-form {
  text-align: left;
}

.login-btn {
  width: 100%;
  margin-top: 20px;
  padding: 12px;
  font-size: 16px;
}

.error-message {
  color: #E53E3E;
  background-color: #FED7D7;
  border: 1px solid #FEB2B2;
  border-radius: 6px;
  padding: 12px;
  margin-top: 20px;
  font-size: 14px;
}

/* Анимации */
.login-card {
  animation: slideUp 0.5s ease-out;
}

@keyframes slideUp {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
</style>