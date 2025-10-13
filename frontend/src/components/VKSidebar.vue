<template>
  <aside class="vk-sidebar">
    <nav class="vk-sidebar-nav">
      <!-- Основные разделы -->
      <div class="vk-nav-section">
        <router-link to="/" class="vk-nav-item" :class="{ active: $route.path === '/' }">
          <span class="vk-nav-icon">👤</span>
          <span class="vk-nav-text">Моя Страница</span>
        </router-link>
        
        <router-link to="/friends" class="vk-nav-item" :class="{ active: $route.path === '/friends' }">
          <span class="vk-nav-icon">👥</span>
          <span class="vk-nav-text">Мои Друзья</span>
        </router-link>
        
        <a href="#" class="vk-nav-item">
          <span class="vk-nav-icon">📷</span>
          <span class="vk-nav-text">Мои Фотографии</span>
        </a>
        
        <a href="#" class="vk-nav-item">
          <span class="vk-nav-icon">🎥</span>
          <span class="vk-nav-text">Мои Видеозаписи</span>
        </a>
        
        <a href="#" class="vk-nav-item">
          <span class="vk-nav-icon">🎵</span>
          <span class="vk-nav-text">Мои Аудиозаписи</span>
        </a>
        
        <a href="#" class="vk-nav-item">
          <span class="vk-nav-icon">💬</span>
          <span class="vk-nav-text">Мои Сообщения</span>
        </a>
        
        <a href="#" class="vk-nav-item">
          <span class="vk-nav-icon">👥</span>
          <span class="vk-nav-text">Мои Группы</span>
        </a>
        
        <router-link to="/feed" class="vk-nav-item" :class="{ active: $route.path === '/feed' }">
          <span class="vk-nav-icon">📰</span>
          <span class="vk-nav-text">Мои Новости</span>
        </router-link>
        
        <a href="#" class="vk-nav-item">
          <span class="vk-nav-icon">💭</span>
          <span class="vk-nav-text">Мои Ответы</span>
        </a>
        
        <a href="#" class="vk-nav-item">
          <span class="vk-nav-icon">🔖</span>
          <span class="vk-nav-text">Мои Закладки</span>
        </a>
        
        <a href="#" class="vk-nav-item">
          <span class="vk-nav-icon">⚙️</span>
          <span class="vk-nav-text">Мои Настройки</span>
        </a>
      </div>
      
      <!-- Разделитель -->
      <div class="vk-nav-divider"></div>
      
      <!-- Дополнительные разделы -->
      <div class="vk-nav-section">
        <a href="#" class="vk-nav-item">
          <span class="vk-nav-icon">📄</span>
          <span class="vk-nav-text">Документы</span>
        </a>
        
        <a href="#" class="vk-nav-item">
          <span class="vk-nav-icon">📢</span>
          <span class="vk-nav-text">Реклама</span>
        </a>
      </div>
    </nav>
  </aside>
</template>

<script>
export default {
  name: 'VKSidebar'
};
</script>

<style scoped>
.vk-sidebar {
  position: fixed;
  left: 0;
  top: 60px; /* Высота хедера */
  width: 200px;
  height: calc(100vh - 60px);
  background-color: #F7F8FA;
  border-right: 1px solid #E1E5E9;
  overflow-y: auto;
  z-index: 100;
}

.vk-sidebar-nav {
  padding: 20px 0;
}

.vk-nav-section {
  margin-bottom: 10px;
}

.vk-nav-item {
  display: flex;
  align-items: center;
  padding: 8px 20px;
  color: #2C5282;
  text-decoration: none;
  font-size: 14px;
  transition: all 0.2s;
  border-left: 3px solid transparent;
}

.vk-nav-item:hover {
  background-color: #E8F4FD;
  color: #1A365D;
}

.vk-nav-item.active {
  background-color: #E8F4FD;
  color: #1A365D;
  border-left-color: #4A76A8;
  font-weight: 500;
}

.vk-nav-icon {
  margin-right: 12px;
  font-size: 16px;
  width: 20px;
  text-align: center;
}

.vk-nav-text {
  flex: 1;
}

.vk-nav-divider {
  height: 1px;
  background-color: #E1E5E9;
  margin: 15px 20px;
}

/* Скроллбар для сайдбара */
.vk-sidebar::-webkit-scrollbar {
  width: 6px;
}

.vk-sidebar::-webkit-scrollbar-track {
  background: #F7F8FA;
}

.vk-sidebar::-webkit-scrollbar-thumb {
  background: #CBD5E0;
  border-radius: 3px;
}

.vk-sidebar::-webkit-scrollbar-thumb:hover {
  background: #A0AEC0;
}
</style>
