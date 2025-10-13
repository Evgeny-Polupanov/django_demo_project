# Многоэтапная сборка для оптимизации размера образа
FROM node:18-alpine as build-stage

# Установка рабочей директории
WORKDIR /app

# Копирование package.json и package-lock.json для кэширования зависимостей
COPY package*.json ./

# Установка всех зависимостей (включая dev для сборки)
RUN npm ci

# Копирование исходного кода
COPY . .

# Установка переменных окружения для сборки
ARG VUE_APP_API_URL
ENV VUE_APP_API_URL=$VUE_APP_API_URL

# Сборка приложения для продакшена
RUN npm run build

# Продакшен стадия с nginx для обслуживания статических файлов
FROM nginx:alpine as production-stage

# Копирование собранных файлов из предыдущей стадии
COPY --from=build-stage /app/dist /usr/share/nginx/html

# Копирование кастомной конфигурации nginx (если нужна)
# COPY nginx.conf /etc/nginx/conf.d/default.conf

# Открытие порта 80
EXPOSE 80

# Запуск nginx
CMD ["nginx", "-g", "daemon off;"]
