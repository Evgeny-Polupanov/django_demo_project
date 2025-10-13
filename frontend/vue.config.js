const { defineConfig } = require('@vue/cli-service')

module.exports = defineConfig({
  transpileDependencies: true,
  
  // Конфигурация для разных окружений
  devServer: {
    port: 8080,
    proxy: {
      // Проксирование API запросов к Django в режиме разработки
      '/api': {
        target: process.env.VUE_APP_API_URL || 'http://localhost:8000',
        changeOrigin: true,
        secure: false
      },
      '/admin': {
        target: process.env.VUE_APP_API_URL || 'http://localhost:8000',
        changeOrigin: true,
        secure: false
      },
      '/static': {
        target: process.env.VUE_APP_API_URL || 'http://localhost:8000',
        changeOrigin: true,
        secure: false
      },
      '/media': {
        target: process.env.VUE_APP_API_URL || 'http://localhost:8000',
        changeOrigin: true,
        secure: false
      }
    }
  },

  // Настройки для продакшена
  publicPath: process.env.NODE_ENV === 'production' ? '/' : '/',
  
  // Переменные окружения доступные в приложении
  chainWebpack: config => {
    config.plugin('define').tap(definitions => {
      Object.assign(definitions[0], {
        'process.env': {
          ...definitions[0]['process.env'],
          VUE_APP_API_URL: JSON.stringify(process.env.VUE_APP_API_URL || 'http://localhost:8000'),
          VUE_APP_ENV: JSON.stringify(process.env.NODE_ENV || 'development')
        }
      })
      return definitions
    })
  }
})
