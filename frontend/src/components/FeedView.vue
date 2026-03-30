<template>
  <div class="feed-page">
    <!-- Create post form -->
    <CreatePostForm @post-created="onPostCreated" />

    <!-- Posts feed -->
    <div v-if="loading" class="feed-loading">
      <div class="spinner"></div>
      <span>Загрузка...</span>
    </div>

    <div v-else-if="posts.length" class="post-list">
      <div v-for="post in posts" :key="post.post_type + '-' + post.id" class="post-card">
        <!-- Post header -->
        <div class="post-header">
          <div class="post-avatar">
            {{ getInitial(post) }}
          </div>
          <div class="post-meta">
            <router-link :to="'/users/' + post.author_id" class="post-author">
              {{ post.author_username }}
            </router-link>
            <span class="post-date">{{ formatDate(post.created_at) }}</span>
          </div>
          <div class="post-type-badge" :class="'type-' + post.post_type">
            {{ postTypeLabel(post.post_type) }}
          </div>
        </div>

        <!-- Text content -->
        <div v-if="post.post_type === 'text' && post.text_content" class="post-body">
          <p class="post-text">{{ post.text_content }}</p>
        </div>

        <!-- Image content -->
        <div v-if="post.post_type === 'image'" class="post-body">
          <div v-if="post.image" class="post-image-wrapper">
            <img :src="post.image" :alt="post.caption || 'Image'" class="post-image" />
          </div>
          <p v-if="post.caption" class="post-caption">{{ post.caption }}</p>
        </div>

        <!-- Video content -->
        <div v-if="post.post_type === 'video'" class="post-body">
          <div class="post-video-link">
            <span class="video-icon">&#9654;</span>
            <a :href="post.video_url" target="_blank" rel="noopener">{{ post.video_url }}</a>
          </div>
        </div>

        <!-- Poll content -->
        <div v-if="post.post_type === 'poll'" class="post-body">
          <div class="post-poll">
            <p class="poll-question">{{ post.question }}</p>
            <div class="poll-options-list">
              <div v-for="(option, idx) in post.options" :key="idx" class="poll-option-item">
                <span class="poll-option-bullet">&#9679;</span>
                {{ option }}
              </div>
            </div>
          </div>
        </div>

        <!-- Tags -->
        <div v-if="post.tags && post.tags.length" class="post-tags">
          <span v-for="tag in post.tags" :key="tag" class="tag">#{{ tag }}</span>
        </div>

        <!-- Footer -->
        <div class="post-footer">
          <div class="post-reactions" v-if="post.reactions && post.reactions.length">
            <span v-for="r in post.reactions" :key="r.reaction_id" class="reaction-badge">
              {{ r.count }}
            </span>
          </div>
          <span class="post-visibility-badge">
            {{ visibilityLabel(post.visibility) }}
          </span>
        </div>
      </div>
    </div>

    <div v-else class="feed-empty">
      <p>Нет записей. Напишите первую!</p>
    </div>
  </div>
</template>

<script>
import apiClient from '@/api/client';
import CreatePostForm from './CreatePostForm.vue';

export default {
  name: 'FeedView',
  components: { CreatePostForm },
  data() {
    return {
      posts: [],
      loading: true,
    };
  },
  async created() {
    await this.fetchPosts();
  },
  methods: {
    async fetchPosts() {
      this.loading = true;
      try {
        const response = await apiClient.get('posts/');
        this.posts = response.data.results || response.data;
      } catch (error) {
        console.error('Error fetching posts:', error);
      } finally {
        this.loading = false;
      }
    },
    onPostCreated() {
      this.fetchPosts();
    },
    getInitial(post) {
      const name = post.author_username || '';
      return name.charAt(0).toUpperCase() || '?';
    },
    formatDate(date) {
      if (!date) return '';
      const d = new Date(date);
      const now = new Date();
      const diffMs = now - d;
      const diffMin = Math.floor(diffMs / 60000);
      const diffHr = Math.floor(diffMs / 3600000);

      if (diffMin < 1) return 'только что';
      if (diffMin < 60) return `${diffMin} мин. назад`;
      if (diffHr < 24) return `${diffHr} ч. назад`;

      return d.toLocaleDateString('ru-RU', {
        day: 'numeric',
        month: 'long',
        hour: '2-digit',
        minute: '2-digit',
      });
    },
    postTypeLabel(type) {
      const labels = {
        text: 'Текст',
        image: 'Фото',
        video: 'Видео',
        poll: 'Опрос',
      };
      return labels[type] || type;
    },
    visibilityLabel(v) {
      const labels = {
        PUBLIC: 'Все',
        FRIENDS: 'Друзья',
        PRIVATE: 'Только я',
      };
      return labels[v] || v;
    },
  },
};
</script>

<style scoped>
.feed-page {
  max-width: 600px;
  margin: 0 auto;
}

/* Loading */
.feed-loading {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  padding: 40px;
  color: #818c99;
  font-size: 14px;
}

.spinner {
  width: 20px;
  height: 20px;
  border: 2px solid #dce1e6;
  border-top-color: #5181b8;
  border-radius: 50%;
  animation: spin 0.6s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

/* Post card */
.post-card {
  background: #fff;
  border: 1px solid #dce1e6;
  border-radius: 12px;
  margin-bottom: 16px;
  overflow: hidden;
}

.post-header {
  display: flex;
  align-items: center;
  padding: 14px 16px 0;
  gap: 10px;
}

.post-avatar {
  width: 40px;
  height: 40px;
  min-width: 40px;
  border-radius: 50%;
  background: #5181b8;
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
  font-weight: 600;
}

.post-meta {
  flex: 1;
}

.post-author {
  display: block;
  color: #2a5885;
  text-decoration: none;
  font-weight: 600;
  font-size: 14px;
  line-height: 18px;
}

.post-author:hover {
  text-decoration: underline;
}

.post-date {
  display: block;
  color: #818c99;
  font-size: 12px;
  line-height: 16px;
}

.post-type-badge {
  font-size: 11px;
  padding: 2px 8px;
  border-radius: 10px;
  font-weight: 500;
  white-space: nowrap;
}

.type-text {
  background: #e4eaf0;
  color: #55677d;
}

.type-image {
  background: #e8f5e9;
  color: #2e7d32;
}

.type-video {
  background: #fff3e0;
  color: #e65100;
}

.type-poll {
  background: #e8eaf6;
  color: #283593;
}

/* Post body */
.post-body {
  padding: 10px 16px;
}

.post-text {
  font-size: 14px;
  line-height: 20px;
  color: #000;
  white-space: pre-wrap;
  word-break: break-word;
}

.post-image-wrapper {
  border-radius: 4px;
  overflow: hidden;
  margin-bottom: 4px;
}

.post-image {
  display: block;
  max-width: 100%;
  max-height: 500px;
  object-fit: contain;
}

.post-caption {
  font-size: 13px;
  color: #000;
  margin-top: 6px;
}

.post-video-link {
  display: flex;
  align-items: center;
  gap: 8px;
  background: #f5f6f8;
  border-radius: 8px;
  padding: 12px;
}

.video-icon {
  color: #5181b8;
  font-size: 18px;
}

.post-video-link a {
  color: #2a5885;
  text-decoration: none;
  font-size: 13px;
  word-break: break-all;
}

.post-video-link a:hover {
  text-decoration: underline;
}

.post-poll {
  background: #f5f6f8;
  border-radius: 8px;
  padding: 14px;
}

.poll-question {
  font-weight: 600;
  font-size: 14px;
  margin-bottom: 10px;
  color: #000;
}

.poll-option-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 6px 0;
  font-size: 13px;
  color: #2c3e50;
}

.poll-option-bullet {
  color: #5181b8;
  font-size: 8px;
}

/* Tags */
.post-tags {
  padding: 0 16px 6px;
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.tag {
  color: #2a5885;
  font-size: 13px;
  cursor: pointer;
}

.tag:hover {
  text-decoration: underline;
}

/* Footer */
.post-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 8px 16px 12px;
  border-top: 1px solid #e7e8ec;
}

.post-reactions {
  display: flex;
  gap: 6px;
}

.reaction-badge {
  background: #e4eaf0;
  color: #55677d;
  font-size: 12px;
  padding: 2px 8px;
  border-radius: 10px;
}

.post-visibility-badge {
  font-size: 12px;
  color: #818c99;
}

/* Empty state */
.feed-empty {
  text-align: center;
  padding: 40px;
  color: #818c99;
  font-size: 14px;
}
</style>
