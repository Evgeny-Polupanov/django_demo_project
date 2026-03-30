import { defineStore } from 'pinia';

export const useToastStore = defineStore('toast', {
  state: () => ({
    toasts: [],
    nextId: 0,
  }),
  actions: {
    show(message, type = 'info', duration = 4000) {
      const id = this.nextId++;
      this.toasts.push({ id, message, type });
      setTimeout(() => this.remove(id), duration);
    },
    success(message) {
      this.show(message, 'success');
    },
    error(message) {
      this.show(message, 'error', 5000);
    },
    remove(id) {
      this.toasts = this.toasts.filter(t => t.id !== id);
    },
  },
});
