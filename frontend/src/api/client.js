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

function getCsrfToken() {
  const match = document.cookie
    .split('; ')
    .find(row => row.startsWith('csrftoken='));
  return match ? match.split('=')[1] : null;
}

// Создание экземпляра axios с базовой конфигурацией
const apiClient = axios.create({
  baseURL: getBaseURL(),
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
  withCredentials: true, // Для поддержки CSRF токенов Django
});

// Автоматически добавляем CSRF-токен ко всем мутирующим запросам
apiClient.interceptors.request.use(config => {
  const method = config.method.toUpperCase();
  if (['POST', 'PUT', 'PATCH', 'DELETE'].includes(method)) {
    const token = getCsrfToken();
    if (token) {
      config.headers['X-CSRFToken'] = token;
    }
  }
  return config;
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
