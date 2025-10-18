<template>
  <div class="vk-layout">
    <!-- Хедер -->
    <VKHeader />
    
    <!-- Сайдбар -->
    <VKSidebar />
    
    <!-- Основной контент -->
    <main class="vk-main-content">
      <div class="vk-content-wrapper">
        <slot />
      </div>
    </main>
  </div>
</template>

<script>
import VKHeader from './VKHeader.vue';
import VKSidebar from './VKSidebar.vue';

export default {
  name: 'VKLayout',
  components: {
    VKHeader,
    VKSidebar
  }
};
</script>

<style scoped>
.vk-layout {
  min-height: 100vh;
  background-color: white;
}

.vk-main-content {
  margin-left: 200px; /* Ширина сайдбара */
  margin-top: 60px; /* Высота хедера */
  min-height: calc(100vh - 60px);
  padding: 20px;
  background-color: white;
}

.vk-content-wrapper {
  max-width: 100%;
  margin: 0;
  background-color: transparent;
  border-radius: 0;
  box-shadow: none;
  overflow: visible;
}

/* Адаптивность для мобильных устройств */
@media (max-width: 768px) {
  .vk-sidebar {
    transform: translateX(-100%);
    transition: transform 0.3s ease;
  }
  
  .vk-sidebar.open {
    transform: translateX(0);
  }
  
  .vk-main-content {
    margin-left: 0;
  }
  
  .vk-content-wrapper {
    margin: 0;
    border-radius: 0;
  }
}
</style>
