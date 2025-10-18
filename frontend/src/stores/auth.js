import { defineStore } from 'pinia';
import apiClient from '@/api/client';

export const useAuthStore = defineStore('auth', {
  state: () => ({
    isAuthenticated: false
  }),
  actions: {
    async checkAuth() {
      try {
        const response = await apiClient.get('check-auth/');
        this.isAuthenticated = response.data.isAuthenticated;
        console.log("Response received");
        console.log(response.data.isAuthenticated);
      } catch (error) {
        this.isAuthenticated = false;
      }
    },
    async logout() {
      try {
        await apiClient.post('users/logout/');
        this.isAuthenticated = false;
        // Редирект на логин после логаута
        window.location.href = '/login';
      } catch (error) {
        console.error('Logout error:', error);
      }
    }
  }
});