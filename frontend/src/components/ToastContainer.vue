<template>
  <div class="toast-container">
    <transition-group name="toast">
      <div
        v-for="toast in toasts"
        :key="toast.id"
        class="toast"
        :class="'toast-' + toast.type"
        @click="remove(toast.id)"
      >
        <span class="toast-icon" v-if="toast.type === 'success'">&#10003;</span>
        <span class="toast-icon" v-else-if="toast.type === 'error'">&#10007;</span>
        <span class="toast-icon" v-else>&#9432;</span>
        <span class="toast-message">{{ toast.message }}</span>
      </div>
    </transition-group>
  </div>
</template>

<script>
import { useToastStore } from '@/stores/toast';
import { computed } from 'vue';

export default {
  name: 'ToastContainer',
  setup() {
    const store = useToastStore();
    return {
      toasts: computed(() => store.toasts),
      remove: (id) => store.remove(id),
    };
  },
};
</script>

<style scoped>
.toast-container {
  position: fixed;
  top: 70px;
  right: 20px;
  z-index: 9999;
  display: flex;
  flex-direction: column;
  gap: 8px;
  max-width: 360px;
}

.toast {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px 16px;
  border-radius: 8px;
  color: #fff;
  font-size: 14px;
  cursor: pointer;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  line-height: 1.4;
}

.toast-success {
  background: #4bb34b;
}

.toast-error {
  background: #e64646;
}

.toast-info {
  background: #5181b8;
}

.toast-icon {
  font-size: 16px;
  flex-shrink: 0;
}

.toast-message {
  flex: 1;
}

.toast-enter-active {
  transition: all 0.3s ease;
}

.toast-leave-active {
  transition: all 0.2s ease;
}

.toast-enter-from {
  opacity: 0;
  transform: translateX(40px);
}

.toast-leave-to {
  opacity: 0;
  transform: translateX(40px);
}
</style>
