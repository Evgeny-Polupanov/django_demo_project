<template>
  <div class="user-detail-page">
    <h2>Профиль пользователя</h2>
    <div v-if="user" class="user-profile">
      <div class="avatar-placeholder">{{ (user.username || '?').charAt(0).toUpperCase() }}</div>
      <div class="user-info">
        <h3>{{ user.first_name || user.username }} {{ user.last_name || '' }}</h3>
        <p><strong>Username:</strong> {{ user.username }}</p>
        <p><strong>Email:</strong> {{ user.email || 'Не указан' }}</p>
        <p><strong>Био:</strong> {{ user.bio || 'Нет биографии' }}</p>
        <p><strong>Дата рождения:</strong> {{ user.date_of_birth || 'Не указана' }}</p>
      </div>
    </div>
    <p v-else-if="!loading">Пользователь не найден</p>

    <!-- Секция постов -->
    <h3>Посты пользователя</h3>
    <div v-if="posts.length" class="post-list">
      <div v-for="post in posts" :key="post.post_type + '-' + post.id" class="post-card">
        <div class="post-header">
          <div class="post-avatar">{{ (user && user.username || '?').charAt(0).toUpperCase() }}</div>
          <div>
            <strong>{{ user.first_name || user.username }} {{ user.last_name || '' }}</strong>
            <span class="post-date">{{ formatDate(post.created_at) }}</span>
          </div>
        </div>

        <div v-if="post.post_type === 'text'" class="post-body">
          <p>{{ post.text_content }}</p>
        </div>
        <div v-else-if="post.post_type === 'image'" class="post-body">
          <img v-if="post.image" :src="post.image" class="post-image" />
          <p v-if="post.caption">{{ post.caption }}</p>
        </div>
        <div v-else-if="post.post_type === 'video'" class="post-body">
          <a :href="post.video_url" target="_blank" rel="noopener">{{ post.video_url }}</a>
        </div>
        <div v-else-if="post.post_type === 'poll'" class="post-body">
          <p><strong>{{ post.question }}</strong></p>
          <ul v-if="post.options">
            <li v-for="(opt, i) in post.options" :key="i">{{ opt }}</li>
          </ul>
        </div>

        <div class="post-tags" v-if="post.tags && post.tags.length">
          <span v-for="tag in post.tags" :key="tag" class="tag">#{{ tag }}</span>
        </div>
      </div>
    </div>
    <p v-else-if="!loading">Посты отсутствуют</p>

    <router-link to="/users" class="back-link">Назад к поиску</router-link>
  </div>
</template>

<script>
import apiClient from '@/api/client';

export default {
  name: 'UserDetailView',
  data() {
    return {
      user: null,
      posts: [],
      loading: true,
    };
  },
  async created() {
    try {
      const userId = this.$route.params.id;
      const userResponse = await apiClient.get(`users/${userId}/`);
      this.user = userResponse.data;

      const postsResponse = await apiClient.get('posts/', {
        params: { author: userId }
      });
      const data = postsResponse.data;
      this.posts = data.results || data || [];
    } catch (error) {
      console.error('Error fetching user data:', error);
    } finally {
      this.loading = false;
    }
  },
  methods: {
    formatDate(date) {
      if (!date) return '';
      return new Date(date).toLocaleDateString('ru-RU', {
        day: 'numeric',
        month: 'long',
        hour: '2-digit',
        minute: '2-digit'
      });
    }
  }
};
</script>

<style scoped>
.user-detail-page {
  max-width: 600px;
  margin: 0 auto;
}

.user-profile {
  border: 1px solid #dce1e6;
  padding: 20px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  margin-bottom: 20px;
  background: #fff;
}

.avatar-placeholder {
  width: 80px;
  height: 80px;
  min-width: 80px;
  border-radius: 50%;
  background-color: #5181b8;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 32px;
  color: white;
  margin-right: 20px;
}

.user-info h3 {
  margin: 0 0 15px;
  color: #2a5885;
}

.user-info p {
  margin: 8px 0;
  font-size: 14px;
  color: #2c3e50;
}

.post-list {
  margin-top: 16px;
}

.post-card {
  border: 1px solid #dce1e6;
  padding: 16px;
  border-radius: 12px;
  margin-bottom: 12px;
  background-color: #fff;
}

.post-header {
  display: flex;
  align-items: center;
  margin-bottom: 10px;
  gap: 10px;
}

.post-avatar {
  width: 36px;
  height: 36px;
  min-width: 36px;
  border-radius: 50%;
  background-color: #5181b8;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  color: white;
  font-weight: 600;
}

.post-date {
  display: block;
  color: #818c99;
  font-size: 12px;
}

.post-body {
  margin: 10px 0;
  font-size: 14px;
  line-height: 20px;
}

.post-image {
  max-width: 100%;
  max-height: 400px;
  border-radius: 8px;
  object-fit: contain;
}

.post-body a {
  color: #2a5885;
}

.post-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-top: 8px;
}

.tag {
  color: #2a5885;
  font-size: 13px;
}

.back-link {
  display: inline-block;
  margin-top: 16px;
  color: #2a5885;
  text-decoration: none;
  font-size: 14px;
}

.back-link:hover {
  text-decoration: underline;
}
</style>
