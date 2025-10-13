<template>
  <div class="home-page">
    <!-- Профиль пользователя -->
    <div class="profile-card">
      <div class="profile-header">
        <div class="profile-avatar">
          <div class="avatar-placeholder">👤</div>
        </div>
        <div class="profile-info">
          <h1 class="profile-name">Добро пожаловать!</h1>
          <p class="profile-status">Online</p>
          <button class="status-btn">изменить статус</button>
        </div>
      </div>
      
      <div class="profile-details">
        <div class="detail-item">
          <span class="detail-label">Статус:</span>
          <span class="detail-value">Активен</span>
        </div>
        <div class="detail-item">
          <span class="detail-label">Дата регистрации:</span>
          <span class="detail-value">Сегодня</span>
        </div>
        <div class="detail-item">
          <span class="detail-label">Роль:</span>
          <span class="detail-value">Пользователь</span>
        </div>
      </div>
      
      <button class="edit-profile-btn">Редактировать страницу</button>
    </div>
    
    <!-- Статистика в горизонтальном ряду -->
    <div class="stats-row">
      <div class="stat-item">
        <div class="stat-icon">👥</div>
        <div class="stat-content">
          <div class="stat-number">0</div>
          <div class="stat-label">Друзья</div>
        </div>
      </div>
      
      <div class="stat-item">
        <div class="stat-icon">📷</div>
        <div class="stat-content">
          <div class="stat-number">0</div>
          <div class="stat-label">Фотографии</div>
        </div>
      </div>
      
      <div class="stat-item">
        <div class="stat-icon">📝</div>
        <div class="stat-content">
          <div class="stat-number">0</div>
          <div class="stat-label">Записи</div>
        </div>
      </div>
    </div>
    
    <!-- Быстрые действия -->
    <div class="quick-actions">
      <h3>Быстрые действия</h3>
      <div class="action-buttons">
        <router-link to="/friends" class="action-btn">
          <span class="action-icon">👥</span>
          <span class="action-text">Найти друзей</span>
        </router-link>
        
        <router-link to="/feed" class="action-btn">
          <span class="action-icon">📰</span>
          <span class="action-text">Новости</span>
        </router-link>
        
        <button class="action-btn">
          <span class="action-icon">⚙️</span>
          <span class="action-text">Настройки</span>
        </button>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'AppHome'
};
</script>

<style scoped>
.home-page {
  padding: 20px;
  background-color: white;
}

.profile-card {
  background: white;
  border-radius: 8px;
  padding: 20px;
  margin-bottom: 20px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  border: 1px solid #E1E5E9;
}

.profile-header {
  display: flex;
  align-items: flex-start;
  margin-bottom: 20px;
}

.profile-avatar {
  margin-right: 20px;
}

.avatar-placeholder {
  width: 80px;
  height: 80px;
  background-color: #E1E5E9;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 32px;
  color: #A0AEC0;
}

.profile-info {
  flex: 1;
}

.profile-name {
  color: #2C3E50;
  font-size: 24px;
  font-weight: 600;
  margin-bottom: 5px;
}

.profile-status {
  color: #4A76A8;
  font-size: 14px;
  margin-bottom: 10px;
}

.status-btn {
  background: none;
  border: none;
  color: #4A76A8;
  font-size: 14px;
  cursor: pointer;
  text-decoration: underline;
}

.status-btn:hover {
  color: #2C5282;
}

.profile-details {
  margin-bottom: 20px;
}

.detail-item {
  display: flex;
  margin-bottom: 8px;
}

.detail-label {
  color: #2C3E50;
  font-weight: 500;
  margin-right: 10px;
  min-width: 120px;
}

.detail-value {
  color: #4A76A8;
}

.edit-profile-btn {
  background-color: #4A76A8;
  color: white;
  border: none;
  padding: 10px 20px;
  border-radius: 6px;
  cursor: pointer;
  font-size: 14px;
  font-weight: 500;
}

.edit-profile-btn:hover {
  background-color: #2C5282;
}

.stats-row {
  display: flex;
  gap: 20px;
  margin-bottom: 20px;
  flex-wrap: wrap;
}

.stat-item {
  background: white;
  border-radius: 8px;
  padding: 20px;
  display: flex;
  align-items: center;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  border: 1px solid #E1E5E9;
  flex: 1;
  min-width: 200px;
}

.stat-icon {
  font-size: 24px;
  margin-right: 15px;
}

.stat-content {
  flex: 1;
}

.stat-number {
  font-size: 24px;
  font-weight: 600;
  color: #2C3E50;
}

.stat-label {
  font-size: 14px;
  color: #718096;
}

.quick-actions {
  background: white;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  border: 1px solid #E1E5E9;
}

.quick-actions h3 {
  color: #2C3E50;
  margin-bottom: 15px;
  font-size: 18px;
}

.action-buttons {
  display: flex;
  gap: 15px;
  flex-wrap: wrap;
}

.action-btn {
  display: flex;
  align-items: center;
  padding: 15px;
  background-color: #F7F8FA;
  border: 1px solid #E1E5E9;
  border-radius: 6px;
  text-decoration: none;
  color: #2C3E50;
  transition: all 0.2s;
  cursor: pointer;
  flex: 1;
  min-width: 150px;
}

.action-btn:hover {
  background-color: #E8F4FD;
  border-color: #4A76A8;
}

.action-icon {
  font-size: 20px;
  margin-right: 10px;
}

.action-text {
  font-size: 14px;
  font-weight: 500;
}

/* Адаптивность */
@media (max-width: 768px) {
  .stats-row {
    flex-direction: column;
  }
  
  .action-buttons {
    flex-direction: column;
  }
  
  .action-btn {
    min-width: auto;
  }
}
</style>