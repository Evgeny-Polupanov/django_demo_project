# Старт проекта
pip install --upgrade pip
pip install -r ./requirements/local.txt
docker compose up -d postgres redis
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
 
Теперь можно увидеть по адресу http://127.0.0.1:8000/ стартовую страницу


# Пример команды создания приложения
python manage.py startapp users

# Запуск тестов
pytest
# Запуск тестов с отображением покрытия
pytest --cov --cov-report term --cov-config=coverage.ini


# Celery
Запуск бита
`celery -A celery_application beat -l debug`
Запуск воркера
`celery -A celery_application worker -Q notifications -l debug -c 4`


# Frontend
Первое создание проекта для фронта
`npm install -g @vue/cli`
Далее обновить npm предложенной командой до 11 версии
`mkdir frontend && cd frontend`
Создаем проект на Vue3
`vue create .`
Устанавливаем доп. пакеты
`npm install axios vue-index`

Для dev:
`npm run serve`

Для production: 
`npm run build`