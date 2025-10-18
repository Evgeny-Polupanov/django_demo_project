<template>
  <header class="vk-header">
    <div class="vk-header-content">
      <!-- Логотип -->
      <div class="vk-logo">
        <div class="vk-logo-icon">В</div>
        <span class="vk-logo-text">контакте</span>
      </div>
      
      <!-- Поиск -->
      <div class="vk-search">
        <input 
          type="text" 
          placeholder="Поиск" 
          class="vk-search-input"
          v-model="searchQuery"
          @keyup.enter="handleSearch"
        />
        <div class="vk-search-icon">🔍</div>
      </div>
      
      <!-- Навигационные ссылки -->
      <nav class="vk-header-nav">
        <router-link to="/users" class="vk-nav-link">люди</router-link>
        <span class="vk-nav-separator">|</span>
        <router-link to="/feed" class="vk-nav-link">новости</router-link>
        <span class="vk-nav-separator">|</span>
        <a href="#" class="vk-nav-link">сообщества</a>
        <span class="vk-nav-separator">|</span>
        <a href="#" class="vk-nav-link">игры</a>
        <span class="vk-nav-separator">|</span>
        <a href="#" class="vk-nav-link">музыка</a>
        <span class="vk-nav-separator">|</span>
        <a href="#" class="vk-nav-link">помощь</a>
        <span class="vk-nav-separator">|</span>
        <button @click="logout" class="vk-logout-btn">выйти</button>
      </nav>
    </div>
  </header>
</template>

<script>
import { useAuthStore } from '@/stores/auth';

export default {
  name: 'VKHeader',
  data() {
    return {
      searchQuery: ''
    };
  },
  methods: {
    handleSearch() {
      if (this.searchQuery.trim()) {
        // Здесь можно добавить логику поиска
        console.log('Поиск:', this.searchQuery);
      }
    },
    logout() {
      const authStore = useAuthStore();
      authStore.logout();
    }
  }
};
</script>

<style scoped>
.vk-header {
  background-color: #4A76A8;
  height: 60px;
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 1000;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.vk-header-content {
  display: flex;
  align-items: center;
  height: 100%;
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
}

.vk-logo {
  display: flex;
  align-items: center;
  margin-right: 30px;
}

.vk-logo-icon {
  width: 32px;
  height: 32px;
  background-color: #2C5282;
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
  font-size: 18px;
  margin-right: 8px;
  border-radius: 4px;
}

.vk-logo-text {
  color: white;
  font-size: 16px;
  font-weight: 500;
}

.vk-search {
  position: relative;
  margin-right: 30px;
  flex: 1;
  max-width: 300px;
}

.vk-search-input {
  width: 100%;
  height: 32px;
  padding: 0 35px 0 12px;
  border: none;
  border-radius: 16px;
  background-color: #5B7FA6;
  color: white;
  font-size: 14px;
  outline: none;
}

.vk-search-input::placeholder {
  color: rgba(255, 255, 255, 0.7);
}

.vk-search-icon {
  position: absolute;
  right: 12px;
  top: 50%;
  transform: translateY(-50%);
  color: rgba(255, 255, 255, 0.7);
  font-size: 14px;
}

.vk-header-nav {
  display: flex;
  align-items: center;
  gap: 8px;
}

.vk-nav-link {
  color: white;
  text-decoration: none;
  font-size: 14px;
  padding: 4px 8px;
  border-radius: 4px;
  transition: background-color 0.2s;
}

.vk-nav-link:hover {
  background-color: rgba(255, 255, 255, 0.1);
}

.vk-nav-link.router-link-active {
  background-color: rgba(255, 255, 255, 0.2);
}

.vk-nav-separator {
  color: rgba(255, 255, 255, 0.5);
  font-size: 12px;
}

.vk-logout-btn {
  background: none;
  border: none;
  color: white;
  font-size: 14px;
  padding: 4px 8px;
  border-radius: 4px;
  cursor: pointer;
  transition: background-color 0.2s;
}

.vk-logout-btn:hover {
  background-color: rgba(255, 255, 255, 0.1);
}
</style>
