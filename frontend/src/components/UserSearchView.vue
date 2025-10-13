<template>
  <div class="friends-page">
    <!-- Заголовок и табы -->
    <div class="friends-header">
      <div class="friends-tabs">
        <button 
          class="tab-btn" 
          :class="{ active: activeTab === 'all' }"
          @click="setActiveTab('all')"
        >
          Все друзья {{ users.length }}
        </button>
        <button 
          class="tab-btn" 
          :class="{ active: activeTab === 'online' }"
          @click="setActiveTab('online')"
        >
          Друзья онлайн {{ onlineUsers }}
        </button>
        <button 
          class="tab-btn" 
          :class="{ active: activeTab === 'requests' }"
          @click="setActiveTab('requests')"
        >
          Заявки в друзья {{ friendRequests.length }}
        </button>
      </div>
      
      <!-- Поиск друзей -->
      <div class="friends-search">
        <div class="search-input-wrapper">
          <input 
            type="text" 
            placeholder="Начните вводить имя друга"
            v-model="searchQuery"
            class="search-input"
          />
          <div class="search-icon">🔍</div>
        </div>
        <button class="find-friends-btn">Найти друзей</button>
      </div>
    </div>
    
    <!-- Основной контент -->
    <div class="friends-content">
      <!-- Список друзей -->
      <div class="friends-list" v-if="activeTab !== 'requests'">
        <div v-for="user in currentUsers" :key="user.id" class="friend-card">
          <div class="friend-avatar">
            <div class="avatar-placeholder">👤</div>
            <div v-if="user.is_online" class="online-indicator"></div>
          </div>
          
          <div class="friend-info">
            <h3 class="friend-name">
              <router-link :to="`/users/${user.id}`">
                {{ user.first_name }} {{ user.last_name }}
              </router-link>
            </h3>
            <p class="friend-university">{{ user.university || 'КемГУ' }}</p>
            <button class="context-btn">Друзья по вузу</button>
            <a href="#" class="message-link">Написать сообщение</a>
            <div v-if="user.is_online" class="online-status">Online</div>
          </div>
          
          <div class="friend-actions">
            <a href="#" class="action-link">Просмотреть друзей</a>
            <a href="#" class="action-link">Предложить друзей</a>
            <a href="#" class="action-link">Убрать из друзей</a>
            <a href="#" class="action-link">Настроить списки</a>
          </div>
        </div>
      </div>
      
      <!-- Заявки в друзья -->
      <div class="friends-list" v-if="activeTab === 'requests'">
        <div v-for="request in friendRequests" :key="request.id" class="friend-card">
          <div class="friend-avatar">
            <div class="avatar-placeholder">👤</div>
          </div>
          
          <div class="friend-info">
            <h3 class="friend-name">
              <router-link :to="`/users/${request.id}`">
                {{ request.first_name }} {{ request.last_name }}
              </router-link>
            </h3>
            <p class="friend-university">{{ request.university || 'КемГУ' }}</p>
            <p class="request-message">{{ request.message || 'Хочет добавить вас в друзья' }}</p>
          </div>
          
          <div class="friend-actions">
            <button class="accept-btn" @click="acceptFriendRequest(request.id)">Принять</button>
            <button class="decline-btn" @click="declineFriendRequest(request.id)">Отклонить</button>
            <a href="#" class="action-link">Просмотреть профиль</a>
          </div>
        </div>
        
        <div v-if="friendRequests.length === 0" class="empty-state">
          <p>Нет новых заявок в друзья</p>
        </div>
      </div>
      
      <!-- Правая панель с фильтрами -->
      <div class="friends-sidebar">
        <!-- Фильтры -->
        <div class="filter-section">
          <h4>Фильтры</h4>
          
          <div class="filter-group">
            <label>Город</label>
            <select class="filter-select">
              <option>Выбор города</option>
              <option>Москва</option>
              <option>Санкт-Петербург</option>
              <option>Кемерово</option>
            </select>
          </div>
          
          <div class="filter-group">
            <label>Возраст</label>
            <div class="age-inputs">
              <select class="filter-select">
                <option>От</option>
                <option>18</option>
                <option>20</option>
                <option>25</option>
              </select>
              <select class="filter-select">
                <option>До</option>
                <option>30</option>
                <option>35</option>
                <option>40</option>
              </select>
            </div>
          </div>
          
          <div class="filter-group">
            <label>Пол</label>
            <div class="radio-group">
              <label class="radio-label">
                <input type="radio" name="gender" value="female">
                Женский
              </label>
              <label class="radio-label">
                <input type="radio" name="gender" value="male">
                Мужской
              </label>
              <label class="radio-label">
                <input type="radio" name="gender" value="any" checked>
                Любой
              </label>
            </div>
          </div>
        </div>
        
        <!-- Навигация -->
        <div class="navigation-section">
          <h4>Мои друзья</h4>
          <div class="nav-links">
            <a href="#" class="nav-link">Мои друзья</a>
            <a href="#" class="nav-link">Поиск друзей</a>
          </div>
        </div>
        
        <!-- Категории друзей -->
        <div class="categories-section">
          <h4>Категории</h4>
          <div class="category-links">
            <a href="#" class="category-link">Лучшие друзья</a>
            <a href="#" class="category-link">Родственники</a>
            <a href="#" class="category-link">Коллеги</a>
            <a href="#" class="category-link">Друзья по вузу</a>
            <a href="#" class="category-link">Друзья по школе</a>
          </div>
        </div>
        
        <!-- Мини-аватары -->
        <div class="mini-avatars">
          <div class="mini-avatar">👤</div>
          <div class="mini-avatar">👤</div>
          <div class="mini-avatar">👤</div>
          <div class="mini-count">3</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'UserSearchView',
  data() {
    return {
      users: [],
      friendRequests: [],
      searchQuery: '',
      onlineUsers: 0,
      activeTab: 'all'
    };
  },
  computed: {
    filteredUsers() {
      if (!this.searchQuery) {
        return this.users;
      }
      return this.users.filter(user => 
        `${user.first_name} ${user.last_name}`.toLowerCase().includes(this.searchQuery.toLowerCase())
      );
    },
    currentUsers() {
      if (this.activeTab === 'online') {
        return this.filteredUsers.filter(user => user.is_online);
      }
      return this.filteredUsers;
    }
  },
  methods: {
    setActiveTab(tab) {
      this.activeTab = tab;
    },
    
    async loadFriends() {
      try {
        const response = await axios.get('friends/');
        this.users = response.data.map(friendship => ({
          ...friendship.friend_user,
          university: 'КемГУ'
        }));
        this.onlineUsers = this.users.filter(user => user.is_online).length;
        console.log('Friends loaded:', this.users);
      } catch (error) {
        console.error('Error loading friends:', error);
        // Fallback к списку всех пользователей если нет друзей
        try {
          const response = await axios.get('users/');
          this.users = response.data['results'].map(user => ({
            ...user,
            university: 'КемГУ'
          }));
          this.onlineUsers = this.users.filter(user => user.is_online).length;
        } catch (fallbackError) {
          console.error('Error loading users:', fallbackError);
        }
      }
    },
    
    async loadFriendRequests() {
      try {
        const response = await axios.get('friends/requests/');
        this.friendRequests = response.data.map(request => ({
          id: request.id,
          ...request.from_user_details,
          university: 'КемГУ',
          message: 'Хочет добавить вас в друзья'
        }));
        console.log('Friend requests loaded:', this.friendRequests);
      } catch (error) {
        console.error('Error loading friend requests:', error);
        this.friendRequests = [];
      }
    },
    
    async acceptFriendRequest(requestId) {
      try {
        await axios.patch(`friends/accept/${requestId}/`);
        console.log('Friend request accepted:', requestId);
        
        // Удаляем заявку из списка
        this.friendRequests = this.friendRequests.filter(req => req.id !== requestId);
        
        // Перезагружаем список друзей для обновления
        await this.loadFriends();
      } catch (error) {
        console.error('Error accepting friend request:', error);
        alert('Ошибка при принятии заявки в друзья');
      }
    },
    
    async declineFriendRequest(requestId) {
      try {
        await axios.patch(`friends/reject/${requestId}/`);
        console.log('Friend request declined:', requestId);
        
        // Удаляем заявку из списка
        this.friendRequests = this.friendRequests.filter(req => req.id !== requestId);
      } catch (error) {
        console.error('Error declining friend request:', error);
        alert('Ошибка при отклонении заявки в друзья');
      }
    }
  },
  
  async created() {
    await this.loadFriends();
    await this.loadFriendRequests();
  }
};
</script>

<style scoped>
.friends-page {
  padding: 20px;
  background-color: white;
}

.friends-header {
  margin-bottom: 20px;
}

.friends-tabs {
  display: flex;
  gap: 0;
  margin-bottom: 20px;
}

.tab-btn {
  background: none;
  border: none;
  padding: 10px 20px;
  color: #4A76A8;
  font-size: 14px;
  cursor: pointer;
  border-bottom: 2px solid transparent;
}

.tab-btn.active {
  color: #2C5282;
  border-bottom-color: #4A76A8;
  font-weight: 500;
}

.tab-btn:hover {
  background-color: #F7F8FA;
}

.friends-search {
  display: flex;
  gap: 10px;
  align-items: center;
}

.search-input-wrapper {
  position: relative;
  flex: 1;
  max-width: 400px;
}

.search-input {
  width: 100%;
  padding: 10px 40px 10px 15px;
  border: 1px solid #E1E5E9;
  border-radius: 6px;
  font-size: 14px;
}

.search-input:focus {
  outline: none;
  border-color: #4A76A8;
}

.search-icon {
  position: absolute;
  right: 12px;
  top: 50%;
  transform: translateY(-50%);
  color: #A0AEC0;
  font-size: 14px;
}

.find-friends-btn {
  background-color: #4A76A8;
  color: white;
  border: none;
  padding: 10px 20px;
  border-radius: 6px;
  font-size: 14px;
  cursor: pointer;
}

.find-friends-btn:hover {
  background-color: #2C5282;
}

.friends-content {
  display: flex;
  gap: 20px;
}

.friends-list {
  flex: 1;
}

.friend-card {
  display: flex;
  align-items: flex-start;
  padding: 15px;
  border: 1px solid #E1E5E9;
  border-radius: 8px;
  margin-bottom: 15px;
  background: white;
}

.friend-avatar {
  position: relative;
  margin-right: 15px;
}

.avatar-placeholder {
  width: 60px;
  height: 60px;
  background-color: #E1E5E9;
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  color: #A0AEC0;
}

.online-indicator {
  position: absolute;
  bottom: 2px;
  right: 2px;
  width: 12px;
  height: 12px;
  background-color: #48BB78;
  border-radius: 50%;
  border: 2px solid white;
}

.friend-info {
  flex: 1;
  margin-right: 15px;
}

.friend-name {
  margin: 0 0 5px 0;
  font-size: 16px;
  font-weight: 600;
}

.friend-name a {
  color: #2C3E50;
  text-decoration: none;
}

.friend-name a:hover {
  color: #4A76A8;
}

.friend-university {
  margin: 0 0 8px 0;
  color: #718096;
  font-size: 14px;
}

.context-btn {
  background-color: #FED7AA;
  color: #C05621;
  border: none;
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 12px;
  margin-bottom: 5px;
  cursor: pointer;
}

.message-link {
  color: #4A76A8;
  text-decoration: none;
  font-size: 14px;
  display: block;
  margin-bottom: 5px;
}

.message-link:hover {
  text-decoration: underline;
}

.online-status {
  color: #48BB78;
  font-size: 12px;
  font-weight: 500;
}

.friend-actions {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.action-link {
  color: #4A76A8;
  text-decoration: none;
  font-size: 12px;
}

.action-link:hover {
  text-decoration: underline;
}

.friends-sidebar {
  width: 250px;
  background: white;
  border: 1px solid #E1E5E9;
  border-radius: 8px;
  padding: 20px;
  height: fit-content;
}

.filter-section,
.navigation-section,
.categories-section {
  margin-bottom: 25px;
}

.filter-section h4,
.navigation-section h4,
.categories-section h4 {
  margin: 0 0 15px 0;
  font-size: 16px;
  color: #2C3E50;
  font-weight: 600;
}

.filter-group {
  margin-bottom: 15px;
}

.filter-group label {
  display: block;
  margin-bottom: 5px;
  font-size: 14px;
  color: #2C3E50;
  font-weight: 500;
}

.filter-select {
  width: 100%;
  padding: 8px;
  border: 1px solid #E1E5E9;
  border-radius: 4px;
  font-size: 14px;
}

.age-inputs {
  display: flex;
  gap: 10px;
}

.age-inputs .filter-select {
  flex: 1;
}

.radio-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.radio-label {
  display: flex;
  align-items: center;
  font-size: 14px;
  color: #2C3E50;
  cursor: pointer;
}

.radio-label input {
  margin-right: 8px;
}

.nav-links {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.nav-link {
  color: #4A76A8;
  text-decoration: none;
  font-size: 14px;
}

.nav-link:hover {
  text-decoration: underline;
}

.category-links {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.category-link {
  color: #4A76A8;
  text-decoration: none;
  font-size: 14px;
}

.category-link:hover {
  text-decoration: underline;
}

.mini-avatars {
  display: flex;
  align-items: center;
  gap: 5px;
}

.mini-avatar {
  width: 30px;
  height: 30px;
  background-color: #E1E5E9;
  border-radius: 4px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
}

.mini-count {
  color: #718096;
  font-size: 12px;
  margin-left: 5px;
}

/* Стили для заявок в друзья */
.request-message {
  color: #718096;
  font-size: 14px;
  font-style: italic;
  margin: 5px 0;
}

.accept-btn {
  background-color: #48BB78;
  color: white;
  border: none;
  padding: 8px 16px;
  border-radius: 4px;
  font-size: 14px;
  cursor: pointer;
  margin-bottom: 5px;
  display: block;
  width: 100%;
}

.accept-btn:hover {
  background-color: #38A169;
}

.decline-btn {
  background-color: #E53E3E;
  color: white;
  border: none;
  padding: 8px 16px;
  border-radius: 4px;
  font-size: 14px;
  cursor: pointer;
  margin-bottom: 5px;
  display: block;
  width: 100%;
}

.decline-btn:hover {
  background-color: #C53030;
}

.empty-state {
  text-align: center;
  padding: 40px 20px;
  color: #718096;
  font-size: 16px;
}

/* Адаптивность */
@media (max-width: 768px) {
  .friends-content {
    flex-direction: column;
  }
  
  .friends-sidebar {
    width: 100%;
  }
  
  .friend-card {
    flex-direction: column;
    text-align: center;
  }
  
  .friend-actions {
    margin-top: 10px;
  }
}
</style>