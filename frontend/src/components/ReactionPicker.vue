<template>
  <div class="reaction-wrapper" @mouseleave="close">
    <!-- Trigger button -->
    <button class="reaction-trigger" @click="toggle" @mouseenter="open">
      <svg width="20" height="20" viewBox="0 0 24 24" fill="none">
        <path d="M1 21h4V9H1v12zm22-11c0-1.1-.9-2-2-2h-6.31l.95-4.57.03-.32c0-.41-.17-.79-.44-1.06L14.17 1 7.59 7.59C7.22 7.95 7 8.45 7 9v10c0 1.1.9 2 2 2h9c.83 0 1.54-.5 1.84-1.22l3.02-7.05c.09-.23.14-.47.14-.73v-2z" fill="currentColor"/>
      </svg>
      <span v-if="totalCount > 0" class="reaction-count">{{ totalCount }}</span>
    </button>

    <!-- Existing reactions display -->
    <div v-if="displayReactions.length" class="reactions-display">
      <button
        v-for="r in displayReactions"
        :key="r.reaction_id"
        class="reaction-chip"
        @click="toggleReaction(r.reaction_id)"
      >
        <span class="reaction-emoji">{{ r.emoji }}</span>
        <span class="reaction-chip-count">{{ r.count }}</span>
      </button>
    </div>

    <!-- Picker popup -->
    <transition name="picker">
      <div v-if="showPicker" class="reaction-picker">
        <button
          v-for="reaction in availableReactions"
          :key="reaction.id"
          class="picker-emoji"
          @click="toggleReaction(reaction.id)"
          :title="reaction.emoji"
        >
          {{ reaction.emoji }}
        </button>
      </div>
    </transition>
  </div>
</template>

<script>
import apiClient from '@/api/client';
import { useToastStore } from '@/stores/toast';

// Shared cache — single in-flight request prevents duplicate API calls
let reactionsCache = null;
let reactionsCachePromise = null;

export default {
  name: 'ReactionPicker',
  props: {
    postId: { type: Number, required: true },
    postType: { type: String, required: true },
    reactions: { type: Array, default: () => [] },
  },
  emits: ['updated'],
  data() {
    return {
      showPicker: false,
      availableReactions: [],
      localReactions: [...this.reactions],
    };
  },
  computed: {
    reactionMap() {
      const map = {};
      for (const r of this.availableReactions) {
        map[r.id] = r.emoji;
      }
      return map;
    },
    displayReactions() {
      return this.localReactions
        .filter(r => r.count > 0)
        .map(r => ({
          ...r,
          emoji: this.reactionMap[r.reaction_id] || '?',
        }));
    },
    totalCount() {
      return this.localReactions.reduce((sum, r) => sum + (r.count || 0), 0);
    },
  },
  watch: {
    reactions(val) {
      this.localReactions = [...val];
    },
  },
  async created() {
    await this.loadReactions();
  },
  methods: {
    async loadReactions() {
      if (reactionsCache) {
        this.availableReactions = reactionsCache;
        return;
      }
      if (!reactionsCachePromise) {
        reactionsCachePromise = apiClient.get('posts/reactions/')
          .then(r => { reactionsCache = r.data; return r.data; })
          .catch(() => []);
      }
      this.availableReactions = await reactionsCachePromise;
    },
    open() {
      this.showPicker = true;
    },
    close() {
      this.showPicker = false;
    },
    toggle() {
      this.showPicker = !this.showPicker;
    },
    async toggleReaction(reactionId) {
      this.showPicker = false;
      try {
        const response = await apiClient.post('posts/reaction-connection/', {
          post_id: this.postId,
          post_type: this.postType,
          reaction_id: reactionId,
        });

        if (response.status === 204) {
          // Removed
          const idx = this.localReactions.findIndex(r => r.reaction_id === reactionId);
          if (idx !== -1) {
            this.localReactions[idx].count = Math.max(0, this.localReactions[idx].count - 1);
          }
        } else {
          // Added
          const idx = this.localReactions.findIndex(r => r.reaction_id === reactionId);
          if (idx !== -1) {
            this.localReactions[idx].count++;
          } else {
            this.localReactions.push({ reaction_id: reactionId, count: 1 });
          }
        }
        this.$emit('updated', this.localReactions);
      } catch (e) {
        if (e.response && e.response.status === 403) {
          useToastStore().error('Войдите, чтобы оставить реакцию');
        }
      }
    },
  },
};
</script>

<style scoped>
.reaction-wrapper {
  position: relative;
  display: flex;
  align-items: center;
  gap: 4px;
}

.reaction-trigger {
  display: flex;
  align-items: center;
  gap: 4px;
  background: none;
  border: none;
  color: #818c99;
  padding: 8px 10px;
  border-radius: 8px;
  cursor: pointer;
  font-size: 13px;
  font-family: inherit;
  transition: background 0.15s, color 0.15s;
}

.reaction-trigger:hover {
  background: #f0f2f5;
  color: #e64646;
}

.reaction-trigger svg {
  width: 20px;
  height: 20px;
}

.reaction-count {
  color: inherit;
}

/* Display existing reactions */
.reactions-display {
  display: flex;
  gap: 4px;
  flex-wrap: wrap;
}

.reaction-chip {
  display: flex;
  align-items: center;
  gap: 3px;
  background: #f0f2f5;
  border: 1px solid transparent;
  border-radius: 12px;
  padding: 2px 8px;
  cursor: pointer;
  font-size: 13px;
  font-family: inherit;
  transition: border-color 0.15s, background 0.15s;
}

.reaction-chip:hover {
  border-color: #5181b8;
  background: #e4eaf0;
}

.reaction-emoji {
  font-size: 14px;
}

.reaction-chip-count {
  color: #55677d;
  font-size: 12px;
}

/* Picker popup */
.reaction-picker {
  position: absolute;
  bottom: 100%;
  left: 0;
  margin-bottom: 6px;
  background: #fff;
  border-radius: 20px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.15);
  padding: 6px 8px;
  display: flex;
  gap: 2px;
  z-index: 100;
}

.picker-emoji {
  width: 36px;
  height: 36px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 22px;
  background: none;
  border: none;
  border-radius: 50%;
  cursor: pointer;
  transition: transform 0.15s, background 0.15s;
}

.picker-emoji:hover {
  transform: scale(1.3);
  background: #f0f2f5;
}

/* Transition */
.picker-enter-active {
  transition: all 0.2s ease;
}

.picker-leave-active {
  transition: all 0.15s ease;
}

.picker-enter-from {
  opacity: 0;
  transform: translateY(8px) scale(0.9);
}

.picker-leave-to {
  opacity: 0;
  transform: translateY(8px) scale(0.9);
}
</style>
