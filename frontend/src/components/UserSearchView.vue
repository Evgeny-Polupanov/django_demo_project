<template>
  <div>
    <h2>Поиск пользователей</h2>
    <!-- Форма поиска (заглушка) -->
    <form @submit.prevent>
      <input type="text" placeholder="Поиск по имени (пока не работает)" disabled />
      <button type="submit" disabled>Поиск</button>
    </form>
    <!-- Список пользователей -->
    <div v-if="users.length" class="user-list">
      <div v-for="user in users" :key="user.id" class="user-card">
        <div class="avatar-placeholder">?</div>
        <div class="user-info">
          <h3>
            <router-link :to="`/users/${user.id}`">
              {{ user.first_name }} {{ user.last_name }}
            </router-link>
          </h3>
          <p><strong>Email:</strong> {{ user.email || 'Не указан' }}</p>
          <p><strong>Био:</strong> {{ user.bio || 'Нет биографии' }}</p>
          <p><strong>Дата рождения:</strong> {{ user.date_of_birth || 'Не указана' }}</p>
        </div>
      </div>
    </div>
    <p v-else>Пользователи не найдены</p>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'UserSearchView',
  data() {
    return {
      users: []
    };
  },
  async created() {
    try {
      const response = await axios.get('users/');
      this.users = response.data['results'];
      console.log('Users fetched:', this.users);
    } catch (error) {
      console.error('Error fetching users:', error);
    }
  }
};
</script>

<style scoped>
div {
  max-width: 800px;
  margin: 0 auto;
}
form {
  margin-bottom: 20px;
}
input {
  padding: 8px;
  width: 300px;
}
button {
  padding: 8px 16px;
  background-color: #42b983;
  color: white;
  border: none;
  cursor: not-allowed;
}
.user-list {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
  gap: 20px;
}
.user-card {
  border: 1px solid #ccc;
  padding: 15px;
  border-radius: 8px;
  display: flex;
  align-items: center;
}
.avatar-placeholder {
  width: 50px;
  height: 50px;
  border-radius: 50%;
  background-color: #ccc;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  color: white;
  margin-right: 15px;
}
.user-info h3 {
  margin: 0 0 10px;
}
.user-info p {
  margin: 5px 0;
}
.user-info a {
  text-decoration: none;
  color: #42b983;
}
.user-info a:hover {
  text-decoration: underline;
}
</style>