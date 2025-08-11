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