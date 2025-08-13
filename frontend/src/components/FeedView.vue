<template>
  <div>
    <h2>Лента постов</h2>
    <div v-if="posts.length" class="post-list">
      <div v-for="post in posts" :key="post.id" class="post-card">
        <div class="post-header">
          <div class="avatar-placeholder">?</div>
          <div>
            <strong>
              <router-link :to="'/users/' + post.author_id">
                {{ post.author_first_name || post.author_username }} {{ post.author_last_name || '' }}
              </router-link>
            </strong>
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
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'FeedView',
  data() {
    return {
      posts: []
    };
  },
  async created() {
    try {
      const response = await axios.get('posts/');
      this.posts = response.data['results'].map(post => ({
        ...post,
        author_first_name: post.first_name, // Предполагаем, что API возвращает first_name
        author_last_name: post.last_name,   // и last_name (нужно обновить API)
        author_username: post.username || `User${post.author_id}` // Fallback
      }));
      console.log('Posts fetched:', this.posts);
    } catch (error) {
      console.error('Error fetching posts:', error);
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
  border-radius: 50%;
  background-color: #ccc;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
  color: white;
  margin-right: 10px;
}
.post-header a {
  text-decoration: none;
  color: #42b983;
}
.post-header a:hover {
  text-decoration: underline;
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
</style>