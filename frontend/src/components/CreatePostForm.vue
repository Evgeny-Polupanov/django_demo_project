<template>
  <div class="create-post">
    <div class="create-post-header">
      <div class="author-avatar">{{ authorInitial }}</div>
      <textarea
        ref="textArea"
        class="create-post-input"
        :placeholder="placeholder"
        v-model="textContent"
        @focus="expanded = true"
        @input="autoResize"
        rows="1"
      ></textarea>
    </div>

    <!-- Image preview -->
    <div v-if="postType === 'image' && imagePreview" class="attachment-preview">
      <div class="image-preview-wrapper">
        <img :src="imagePreview" alt="Preview" class="image-preview" />
        <button class="remove-attachment" @click="removeImage">&times;</button>
      </div>
      <input
        v-model="caption"
        class="caption-input"
        placeholder="Добавьте подпись..."
      />
    </div>

    <!-- Video URL input -->
    <div v-if="postType === 'video'" class="attachment-input">
      <div class="video-url-wrapper">
        <span class="video-url-icon">&#127909;</span>
        <input
          v-model="videoUrl"
          class="video-url-input"
          placeholder="Вставьте ссылку на видео (YouTube, Vimeo...)"
        />
        <button v-if="videoUrl" class="remove-attachment-inline" @click="removeVideo">&times;</button>
      </div>
    </div>

    <!-- Poll editor -->
    <div v-if="postType === 'poll'" class="poll-editor">
      <input
        v-model="pollQuestion"
        class="poll-question-input"
        placeholder="Тема опроса"
      />
      <div class="poll-options">
        <div v-for="(option, index) in pollOptions" :key="index" class="poll-option-row">
          <input
            v-model="pollOptions[index]"
            class="poll-option-input"
            :placeholder="'Вариант ' + (index + 1)"
          />
          <button
            v-if="pollOptions.length > 2"
            class="remove-option"
            @click="removeOption(index)"
          >&times;</button>
        </div>
      </div>
      <button
        v-if="pollOptions.length < 10"
        class="add-option-btn"
        @click="addOption"
      >+ Добавить вариант</button>
    </div>

    <!-- Bottom toolbar -->
    <div class="create-post-toolbar" v-show="expanded || postType !== 'text'">
      <div class="toolbar-attachments">
        <button
          class="toolbar-btn"
          :class="{ active: postType === 'image' }"
          @click="triggerImageUpload"
          title="Фотография"
        >
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
            <path d="M21 19V5c0-1.1-.9-2-2-2H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2zM8.5 13.5l2.5 3.01L14.5 12l4.5 6H5l3.5-4.5z" fill="currentColor"/>
          </svg>
          <span class="toolbar-btn-label">Фото</span>
        </button>
        <button
          class="toolbar-btn"
          :class="{ active: postType === 'video' }"
          @click="toggleVideo"
          title="Видеозапись"
        >
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
            <path d="M17 10.5V7c0-.55-.45-1-1-1H4c-.55 0-1 .45-1 1v10c0 .55.45 1 1 1h12c.55 0 1-.45 1-1v-3.5l4 4v-11l-4 4z" fill="currentColor"/>
          </svg>
          <span class="toolbar-btn-label">Видео</span>
        </button>
        <button
          class="toolbar-btn"
          :class="{ active: postType === 'poll' }"
          @click="togglePoll"
          title="Опрос"
        >
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
            <path d="M19 3H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zm-2 10H7v-2h10v2zm0-4H7V7h10v2z" fill="currentColor"/>
          </svg>
          <span class="toolbar-btn-label">Опрос</span>
        </button>
      </div>

      <div class="toolbar-right">
        <select v-model="visibility" class="visibility-select">
          <option value="PUBLIC">Все</option>
          <option value="FRIENDS">Друзья</option>
          <option value="PRIVATE">Только я</option>
        </select>
        <button
          class="publish-btn"
          :disabled="!canPublish || publishing"
          @click="publish"
        >
          {{ publishing ? 'Отправка...' : 'Опубликовать' }}
        </button>
      </div>
    </div>

    <!-- Hidden file input -->
    <input
      ref="fileInput"
      type="file"
      accept="image/jpeg,image/png,image/gif"
      style="display: none"
      @change="onImageSelected"
    />

    <!-- Error message -->
    <div v-if="error" class="create-post-error">{{ error }}</div>
  </div>
</template>

<script>
import apiClient from '@/api/client';
import { useToastStore } from '@/stores/toast';

export default {
  name: 'CreatePostForm',
  emits: ['post-created'],
  data() {
    return {
      expanded: false,
      publishing: false,
      error: '',
      postType: 'text',
      textContent: '',
      // image
      imageFile: null,
      imagePreview: null,
      caption: '',
      // video
      videoUrl: '',
      // poll
      pollQuestion: '',
      pollOptions: ['', ''],
      // common
      visibility: 'PUBLIC',
    };
  },
  computed: {
    authorInitial() {
      return 'Я';
    },
    placeholder() {
      return 'Что у вас нового?';
    },
    canPublish() {
      switch (this.postType) {
        case 'text':
          return this.textContent.trim().length > 0;
        case 'image':
          return this.imageFile !== null;
        case 'video':
          return this.videoUrl.trim().length > 0;
        case 'poll':
          return (
            this.pollQuestion.trim().length > 0 &&
            this.pollOptions.filter(o => o.trim()).length >= 2
          );
        default:
          return false;
      }
    },
  },
  methods: {
    autoResize() {
      const el = this.$refs.textArea;
      el.style.height = 'auto';
      el.style.height = el.scrollHeight + 'px';
    },

    // --- Image ---
    triggerImageUpload() {
      if (this.postType === 'image' && this.imageFile) {
        this.removeImage();
        return;
      }
      this.resetAttachments();
      this.postType = 'image';
      this.$refs.fileInput.click();
    },
    onImageSelected(e) {
      const file = e.target.files[0];
      if (!file) {
        if (!this.imageFile) this.postType = 'text';
        return;
      }
      if (file.size > 10 * 1024 * 1024) {
        this.error = 'Файл слишком большой. Максимум 10 МБ.';
        this.postType = 'text';
        return;
      }
      this.error = '';
      this.imageFile = file;
      this.imagePreview = URL.createObjectURL(file);
    },
    removeImage() {
      if (this.imagePreview) URL.revokeObjectURL(this.imagePreview);
      this.imageFile = null;
      this.imagePreview = null;
      this.caption = '';
      this.postType = 'text';
      this.$refs.fileInput.value = '';
    },

    // --- Video ---
    toggleVideo() {
      if (this.postType === 'video') {
        this.removeVideo();
        return;
      }
      this.resetAttachments();
      this.postType = 'video';
    },
    removeVideo() {
      this.videoUrl = '';
      this.postType = 'text';
    },

    // --- Poll ---
    togglePoll() {
      if (this.postType === 'poll') {
        this.resetPoll();
        return;
      }
      this.resetAttachments();
      this.postType = 'poll';
    },
    addOption() {
      if (this.pollOptions.length < 10) {
        this.pollOptions.push('');
      }
    },
    removeOption(index) {
      this.pollOptions.splice(index, 1);
    },
    resetPoll() {
      this.pollQuestion = '';
      this.pollOptions = ['', ''];
      this.postType = 'text';
    },

    resetAttachments() {
      this.removeImage();
      this.videoUrl = '';
      this.pollQuestion = '';
      this.pollOptions = ['', ''];
    },

    // --- Publish ---
    async publish() {
      this.publishing = true;
      this.error = '';

      try {
        // Get CSRF token
        await apiClient.get('get-csrf/');

        let response;

        if (this.postType === 'image') {
          const formData = new FormData();
          formData.append('post_type', 'image');
          formData.append('image', this.imageFile);
          formData.append('visibility', this.visibility);
          if (this.caption.trim()) formData.append('caption', this.caption);

          response = await apiClient.post('posts/', formData, {
            headers: { 'Content-Type': 'multipart/form-data' },
          });
        } else {
          const payload = {
            post_type: this.postType,
            visibility: this.visibility,
          };

          if (this.postType === 'text') {
            payload.text_content = this.textContent;
          } else if (this.postType === 'video') {
            payload.video_url = this.videoUrl;
          } else if (this.postType === 'poll') {
            payload.question = this.pollQuestion;
            payload.options = this.pollOptions.filter(o => o.trim());
          }

          response = await apiClient.post('posts/', payload);
        }

        // Success — reset form
        this.textContent = '';
        this.resetAttachments();
        this.postType = 'text';
        this.visibility = 'PUBLIC';
        this.expanded = false;

        // Reset textarea height
        this.$nextTick(() => {
          if (this.$refs.textArea) {
            this.$refs.textArea.style.height = 'auto';
          }
        });

        useToastStore().success('Запись опубликована');
        this.$emit('post-created', response?.data);
      } catch (err) {
        const data = err?.response?.data;
        if (typeof data === 'string') {
          this.error = data;
        } else if (data?.detail) {
          this.error = data.detail;
        } else if (data) {
          this.error = Object.values(data).flat().join('. ');
        } else {
          this.error = 'Не удалось опубликовать запись. Попробуйте ещё раз.';
        }
      } finally {
        this.publishing = false;
      }
    },
  },
};
</script>

<style scoped>
.create-post {
  background: #fff;
  border: 1px solid #dce1e6;
  border-radius: 12px;
  margin-bottom: 16px;
  overflow: hidden;
}

.create-post-header {
  display: flex;
  align-items: flex-start;
  padding: 16px 16px 8px;
  gap: 12px;
}

.author-avatar {
  width: 36px;
  height: 36px;
  min-width: 36px;
  border-radius: 50%;
  background: #5181b8;
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  font-weight: 600;
  margin-top: 2px;
}

.create-post-input {
  flex: 1;
  border: none;
  outline: none;
  resize: none;
  font-size: 14px;
  line-height: 20px;
  color: #000;
  font-family: inherit;
  padding: 8px 0;
  min-height: 36px;
  max-height: 300px;
  overflow-y: auto;
}

.create-post-input::placeholder {
  color: #818c99;
}

/* Attachment preview */
.attachment-preview {
  padding: 0 16px 8px;
}

.image-preview-wrapper {
  position: relative;
  display: inline-block;
  max-width: 100%;
  border-radius: 8px;
  overflow: hidden;
}

.image-preview {
  max-width: 100%;
  max-height: 300px;
  border-radius: 8px;
  display: block;
  object-fit: cover;
}

.remove-attachment {
  position: absolute;
  top: 8px;
  right: 8px;
  width: 28px;
  height: 28px;
  border-radius: 50%;
  background: rgba(0, 0, 0, 0.55);
  color: #fff;
  border: none;
  font-size: 18px;
  line-height: 1;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: background 0.15s;
}

.remove-attachment:hover {
  background: rgba(0, 0, 0, 0.75);
}

.caption-input {
  width: 100%;
  border: none;
  border-top: 1px solid #e7e8ec;
  outline: none;
  padding: 10px 0;
  font-size: 13px;
  color: #000;
  font-family: inherit;
  margin-top: 8px;
}

.caption-input::placeholder {
  color: #818c99;
}

/* Video URL */
.attachment-input {
  padding: 0 16px 8px;
}

.video-url-wrapper {
  display: flex;
  align-items: center;
  background: #f5f6f8;
  border-radius: 8px;
  padding: 8px 12px;
  gap: 8px;
}

.video-url-icon {
  font-size: 18px;
  color: #818c99;
}

.video-url-input {
  flex: 1;
  border: none;
  outline: none;
  background: transparent;
  font-size: 13px;
  color: #000;
  font-family: inherit;
}

.video-url-input::placeholder {
  color: #818c99;
}

.remove-attachment-inline {
  background: none;
  border: none;
  color: #818c99;
  font-size: 18px;
  cursor: pointer;
  padding: 0 4px;
  line-height: 1;
}

.remove-attachment-inline:hover {
  color: #e64646;
}

/* Poll editor */
.poll-editor {
  padding: 0 16px 8px;
}

.poll-question-input {
  width: 100%;
  border: none;
  border-bottom: 2px solid #5181b8;
  outline: none;
  padding: 8px 0;
  font-size: 15px;
  font-weight: 500;
  color: #000;
  font-family: inherit;
  margin-bottom: 12px;
}

.poll-question-input::placeholder {
  color: #818c99;
  font-weight: 400;
}

.poll-option-row {
  display: flex;
  align-items: center;
  margin-bottom: 8px;
  gap: 8px;
}

.poll-option-input {
  flex: 1;
  border: 1px solid #dce1e6;
  border-radius: 8px;
  padding: 8px 12px;
  font-size: 13px;
  color: #000;
  font-family: inherit;
  outline: none;
  transition: border-color 0.15s;
}

.poll-option-input:focus {
  border-color: #5181b8;
}

.remove-option {
  background: none;
  border: none;
  color: #818c99;
  font-size: 20px;
  cursor: pointer;
  padding: 0 4px;
  line-height: 1;
}

.remove-option:hover {
  color: #e64646;
}

.add-option-btn {
  background: none;
  border: none;
  color: #5181b8;
  font-size: 13px;
  cursor: pointer;
  padding: 4px 0;
  font-family: inherit;
}

.add-option-btn:hover {
  text-decoration: underline;
}

/* Toolbar */
.create-post-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 8px 16px 12px;
  border-top: 1px solid #e7e8ec;
}

.toolbar-attachments {
  display: flex;
  gap: 4px;
}

.toolbar-btn {
  display: flex;
  align-items: center;
  gap: 4px;
  background: none;
  border: none;
  color: #818c99;
  padding: 6px 10px;
  border-radius: 8px;
  cursor: pointer;
  font-size: 13px;
  font-family: inherit;
  transition: background 0.15s, color 0.15s;
}

.toolbar-btn:hover {
  background: #f5f6f8;
  color: #5181b8;
}

.toolbar-btn.active {
  color: #5181b8;
  background: #e4eaf0;
}

.toolbar-btn svg {
  width: 20px;
  height: 20px;
}

.toolbar-btn-label {
  display: none;
}

@media (min-width: 600px) {
  .toolbar-btn-label {
    display: inline;
  }
}

.toolbar-right {
  display: flex;
  align-items: center;
  gap: 8px;
}

.visibility-select {
  border: 1px solid #dce1e6;
  border-radius: 8px;
  padding: 6px 10px;
  font-size: 13px;
  color: #55677d;
  background: #fff;
  outline: none;
  cursor: pointer;
  font-family: inherit;
}

.visibility-select:focus {
  border-color: #5181b8;
}

.publish-btn {
  background: #5181b8;
  color: #fff;
  border: none;
  border-radius: 8px;
  padding: 8px 20px;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  font-family: inherit;
  transition: background 0.15s;
}

.publish-btn:hover:not(:disabled) {
  background: #4a76a8;
}

.publish-btn:disabled {
  background: #aec5dc;
  cursor: default;
}

/* Error */
.create-post-error {
  padding: 8px 16px 12px;
  color: #e64646;
  font-size: 13px;
}
</style>
