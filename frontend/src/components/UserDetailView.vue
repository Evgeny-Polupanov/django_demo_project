<template>
  <div>
    <h2>Профиль пользователя</h2>
    <div v-if="user" class="user-profile">
      <div class="avatar-placeholder">?</div>
      <div class="user-info">
        <h3>{{ user.first_name || user.username }} {{ user.last_name || '' }}</h3>
        <p><strong>Username:</strong> {{ user.username }}</p>
        <p><strong>Email:</strong> {{ user.email || 'Не указан' }}</p>
        <p><strong>Био:</strong> {{ user.bio || 'Нет биографии' }}</p>
        <p><strong>Дата рождения:</strong> {{ user.date_of_birth || 'Не указана' }}</p>
      </div>
    </div>
    <p v-else>Пользователь не найден</p>

    <!-- Секция постов -->
    <h3>Посты пользователя</h3>
    <div v-if="posts.length" class="post-list">
      <div v-for="post in posts" :key="post.id" class="post-card">
        <div class="post-header">
          <div class="avatar-placeholder">?</div>
          <div>
            <strong>{{ user.first_name || user.username }} {{ user.last_name || '' }}</strong>
            <span class="post-date">{{ formatDate(post.created_at) }}</span>
          </div>
        </div>
        <p class="post-content">{{ post.content }}</p>
        <div class="post-tags" v-if="post.tags.length">
          <span v-for="tag in post.tags" :key="tag" class="tag">{{ tag }}</span>
        </div>
        <p class="post-visibility">Видимость: {{ post.visibility }}</p>
      </div>
    </div>
    <p v-else>Посты отсутствуют</p>

    <router-link to="/users">Назад к поиску</router-link>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'UserDetailView',
  data() {
    return {
      user: null,
      posts: []
    };
  },
  async created() {
    try {
      const userId = this.$route.params.id;
      // Получение данных пользователя
      const userResponse = await axios.get(`users/${userId}/`);
      this.user = userResponse.data;
      console.log('User fetched:', this.user);

      // Получение постов пользователя
      const postsResponse = await axios.get('posts/', {
        params: { author: userId }
      });
      this.posts = postsResponse.data['results'];
      console.log('Posts fetched:', this.posts);
    } catch (error) {
      console.error('Error fetching data:', error);
      if (error.response) {
        console.log('Error response:', error.response.data, error.response.status);
      }
    }
  },
  methods: {
    formatDate(date) {
      return new Date(date).toLocaleDateString('ru-RU', {
        year: 'numeric',
        month: 'long',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
      });
    }
  }
};
</script>

<style scoped>
div {
  max-width: 600px;
  margin: 0 auto;
}
.user-profile {
  border: 1px solid #ccc;
  padding: 20px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  margin-bottom: 20px;
}
.avatar-placeholder {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  background-color: #ccc;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 32px;
  color: white;
  margin-right: 20px;
}
.user-info h3 {
  margin: 0 0 15px;
}
.user-info p {
  margin: 8px 0;
}
.post-list {
  margin-top: 20px;
}
.post-card {
  border: 1px solid #e0e0e0;
  padding: 15px;
  border-radius: 8px;
  margin-bottom: 15px;
  background-color: #fff;
}
.post-header {
  display: flex;
  align-items: center;
  margin-bottom: 10px;
}
.post-header .avatar-placeholder {
  width: 40px;
  height: 40px;
  font-size: 20px;
  margin-right: 10px;
}
.post-date {
  display: block;
  color: #888;
  font-size: 0.9em;
}
.post-content {
  margin: 10px 0;
}
.post-tags {
  margin-top: 10px;
}
.tag {
  background-color: #e0f7fa;
  color: #006064;
  padding: 4px 8px;
  border-radius: 12px;
  margin-right: 5px;
  font-size: 0.8em;
}
.post-visibility {
  color: #888;
  font-size: 0.9em;
}
a {
  display: inline-block;
  margin-top: 10px;
  color: #42b983;
  text-decoration: none;
}
a:hover {
  text-decoration: underline;
}
</style>