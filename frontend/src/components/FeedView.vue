<template>
  <div class="feed-page">
    <CreatePostForm @post-created="onPostCreated" />

    <div v-if="loading" class="feed-loading">
      <div class="spinner"></div>
      <span>Загрузка...</span>
    </div>

    <div v-else-if="posts.length" class="post-list">
      <div v-for="post in posts" :key="post.post_type + '-' + post.id" class="post-card">
        <!-- Header -->
        <div class="post-header">
          <router-link :to="'/users/' + post.author_id" class="post-avatar">
            {{ getInitial(post) }}
          </router-link>
          <div class="post-meta">
            <router-link :to="'/users/' + post.author_id" class="post-author">
              {{ post.author_username }}
            </router-link>
            <span class="post-date">{{ formatDate(post.created_at) }}</span>
          </div>
        </div>

        <!-- Text -->
        <div v-if="post.post_type === 'text' && post.text_content" class="post-body">
          <p class="post-text">{{ post.text_content }}</p>
        </div>

        <!-- Image -->
        <div v-else-if="post.post_type === 'image'" class="post-body">
          <div v-if="post.image" class="post-image-wrapper">
            <img :src="post.image" :alt="post.caption || ''" class="post-image" loading="lazy" />
          </div>
          <p v-if="post.caption" class="post-caption">{{ post.caption }}</p>
        </div>

        <!-- Video -->
        <div v-else-if="post.post_type === 'video'" class="post-body">
          <div v-if="youtubeId(post.video_url)" class="post-video-embed">
            <iframe
              :src="'https://www.youtube.com/embed/' + youtubeId(post.video_url)"
              frameborder="0"
              allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
              allowfullscreen
            ></iframe>
          </div>
          <div v-else class="post-video-link">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" class="video-icon-svg">
              <path d="M8 5v14l11-7z" fill="currentColor"/>
            </svg>
            <a :href="post.video_url" target="_blank" rel="noopener">{{ post.video_url }}</a>
          </div>
        </div>

        <!-- Poll -->
        <div v-else-if="post.post_type === 'poll'" class="post-body">
          <div class="post-poll">
            <div class="poll-header">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none">
                <path d="M19 3H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zm-2 10H7v-2h10v2zm0-4H7V7h10v2z" fill="#5181b8"/>
              </svg>
              <span>Опрос</span>
            </div>
            <p class="poll-question">{{ post.question }}</p>
            <div class="poll-options-list">
              <div v-for="(option, idx) in post.options" :key="idx" class="poll-option-item">
                <div class="poll-option-bar">
                  <div class="poll-option-fill" :style="{ width: '0%' }"></div>
                  <span class="poll-option-text">{{ option }}</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Tags -->
        <div v-if="post.tags && post.tags.length" class="post-tags">
          <span v-for="tag in post.tags" :key="tag" class="tag">#{{ tag }}</span>
        </div>

        <!-- Footer actions -->
        <div class="post-footer">
          <div class="post-actions">
            <ReactionPicker
              :post-id="post.id"
              :post-type="post.post_type"
              :reactions="post.reactions || []"
            />
            <button class="action-btn">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none">
                <path d="M21.99 4c0-1.1-.89-2-1.99-2H4c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h14l4 4-.01-18z" fill="currentColor"/>
              </svg>
            </button>
            <button class="action-btn">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none">
                <path d="M18 16.08c-.76 0-1.44.3-1.96.77L8.91 12.7c.05-.23.09-.46.09-.7s-.04-.47-.09-.7l7.05-4.11c.54.5 1.25.81 2.04.81 1.66 0 3-1.34 3-3s-1.34-3-3-3-3 1.34-3 3c0 .24.04.47.09.7L8.04 9.81C7.5 9.31 6.79 9 6 9c-1.66 0-3 1.34-3 3s1.34 3 3 3c.79 0 1.5-.31 2.04-.81l7.12 4.16c-.05.21-.08.43-.08.65 0 1.61 1.31 2.92 2.92 2.92 1.61 0 2.92-1.31 2.92-2.92s-1.31-2.92-2.92-2.92z" fill="currentColor"/>
              </svg>
            </button>
          </div>
          <span class="post-visibility-badge" :title="visibilityLabel(post.visibility)">
            <svg v-if="post.visibility === 'PUBLIC'" width="14" height="14" viewBox="0 0 24 24" fill="none">
              <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-1 17.93c-3.95-.49-7-3.85-7-7.93 0-.62.08-1.21.21-1.79L9 15v1c0 1.1.9 2 2 2v1.93zm6.9-2.54c-.26-.81-1-1.39-1.9-1.39h-1v-3c0-.55-.45-1-1-1H8v-2h2c.55 0 1-.45 1-1V7h2c1.1 0 2-.9 2-2v-.41c2.93 1.19 5 4.06 5 7.41 0 2.08-.8 3.97-2.1 5.39z" fill="currentColor"/>
            </svg>
            <svg v-else-if="post.visibility === 'FRIENDS'" width="14" height="14" viewBox="0 0 24 24" fill="none">
              <path d="M16 11c1.66 0 2.99-1.34 2.99-3S17.66 5 16 5c-1.66 0-3 1.34-3 3s1.34 3 3 3zm-8 0c1.66 0 2.99-1.34 2.99-3S9.66 5 8 5C6.34 5 5 6.34 5 8s1.34 3 3 3zm0 2c-2.33 0-7 1.17-7 3.5V19h14v-2.5c0-2.33-4.67-3.5-7-3.5zm8 0c-.29 0-.62.02-.97.05 1.16.84 1.97 1.97 1.97 3.45V19h6v-2.5c0-2.33-4.67-3.5-7-3.5z" fill="currentColor"/>
            </svg>
            <svg v-else width="14" height="14" viewBox="0 0 24 24" fill="none">
              <path d="M18 8h-1V6c0-2.76-2.24-5-5-5S7 3.24 7 6v2H6c-1.1 0-2 .9-2 2v10c0 1.1.9 2 2 2h12c1.1 0 2-.9 2-2V10c0-1.1-.9-2-2-2zm-6 9c-1.1 0-2-.9-2-2s.9-2 2-2 2 .9 2 2-.9 2-2 2zm3.1-9H8.9V6c0-1.71 1.39-3.1 3.1-3.1 1.71 0 3.1 1.39 3.1 3.1v2z" fill="currentColor"/>
            </svg>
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
import ReactionPicker from './ReactionPicker.vue';

export default {
  name: 'FeedView',
  components: { CreatePostForm, ReactionPicker },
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
      return (post.author_username || '?').charAt(0).toUpperCase();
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
    youtubeId(url) {
      if (!url) return null;
      const m = url.match(/(?:youtube\.com\/watch\?v=|youtu\.be\/)([a-zA-Z0-9_-]{11})/);
      return m ? m[1] : null;
    },
    visibilityLabel(v) {
      return { PUBLIC: 'Все', FRIENDS: 'Друзья', PRIVATE: 'Только я' }[v] || v;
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
}

/* Header */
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
  text-decoration: none;
  transition: opacity 0.15s;
}

.post-avatar:hover {
  opacity: 0.85;
}

.post-meta {
  flex: 1;
  min-width: 0;
}

.post-author {
  display: block;
  color: #2a5885;
  text-decoration: none;
  font-weight: 600;
  font-size: 13px;
  line-height: 18px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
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

/* Post body */
.post-body {
  padding: 10px 16px;
}

.post-text {
  font-size: 14px;
  line-height: 21px;
  color: #000;
  white-space: pre-wrap;
  word-break: break-word;
}

/* Image */
.post-image-wrapper {
  border-radius: 4px;
  overflow: hidden;
  background: #f5f6f8;
}

.post-image {
  display: block;
  width: 100%;
  max-height: 500px;
  object-fit: contain;
}

.post-caption {
  font-size: 13px;
  color: #000;
  margin-top: 8px;
  line-height: 18px;
}

/* Video embed */
.post-video-embed {
  position: relative;
  padding-bottom: 56.25%; /* 16:9 */
  height: 0;
  border-radius: 8px;
  overflow: hidden;
  background: #000;
}

.post-video-embed iframe {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
}

.post-video-link {
  display: flex;
  align-items: center;
  gap: 10px;
  background: #f5f6f8;
  border-radius: 8px;
  padding: 12px 14px;
}

.video-icon-svg {
  color: #5181b8;
  flex-shrink: 0;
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

/* Poll */
.post-poll {
  background: #f5f6f8;
  border-radius: 10px;
  padding: 14px 16px;
}

.poll-header {
  display: flex;
  align-items: center;
  gap: 6px;
  color: #5181b8;
  font-size: 12px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.3px;
  margin-bottom: 8px;
}

.poll-question {
  font-weight: 600;
  font-size: 14px;
  margin-bottom: 12px;
  color: #000;
  line-height: 20px;
}

.poll-option-item {
  margin-bottom: 6px;
}

.poll-option-bar {
  position: relative;
  background: #fff;
  border: 1px solid #dce1e6;
  border-radius: 8px;
  padding: 8px 12px;
  cursor: pointer;
  transition: border-color 0.15s;
}

.poll-option-bar:hover {
  border-color: #5181b8;
}

.poll-option-fill {
  position: absolute;
  top: 0;
  left: 0;
  height: 100%;
  background: #e4eaf0;
  border-radius: 7px;
  transition: width 0.3s;
}

.poll-option-text {
  position: relative;
  font-size: 13px;
  color: #2c3e50;
  z-index: 1;
}

/* Tags */
.post-tags {
  padding: 2px 16px 8px;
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
  padding: 4px 8px 4px 4px;
}

.post-actions {
  display: flex;
}

.action-btn {
  display: flex;
  align-items: center;
  gap: 4px;
  background: none;
  border: none;
  color: #818c99;
  padding: 8px 12px;
  border-radius: 8px;
  cursor: pointer;
  font-size: 13px;
  font-family: inherit;
  transition: background 0.15s, color 0.15s;
}

.action-btn:hover {
  background: #f0f2f5;
  color: #5181b8;
}

.action-btn svg {
  width: 20px;
  height: 20px;
}

.like-btn.liked {
  color: #e64646;
}

.post-visibility-badge {
  color: #b8c1cc;
  display: flex;
  align-items: center;
  padding: 4px;
}

/* Empty state */
.feed-empty {
  text-align: center;
  padding: 40px;
  color: #818c99;
  font-size: 14px;
}
</style>
