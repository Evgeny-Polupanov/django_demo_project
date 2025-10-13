import axios from 'axios';

// Определение базового URL в зависимости от окружения
const getBaseURL = () => {
  // В продакшене (Docker) используем относительные пути
  if (process.env.NODE_ENV === 'production') {
    return '/api/';
  }
  
  // В разработке используем переменную окружения или localhost:8000
  const apiUrl = process.env.VUE_APP_API_URL;
  return `${apiUrl}/api/`;
};

// Создание экземпляра axios с базовой конфигурацией
const apiClient = axios.create({
  baseURL: getBaseURL(),
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
  withCredentials: true, // Для поддержки CSRF токенов Django
});

// Интерцептор для обработки ошибок
apiClient.interceptors.response.use(
  response => response,
  error => {
    console.error('API Error:', error);
    return Promise.reject(error);
  }
);

export default apiClient;
