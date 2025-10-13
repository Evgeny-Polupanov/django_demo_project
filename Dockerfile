FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements/ /app/requirements/

RUN pip install --no-cache-dir -r /app/requirements/base.txt

COPY . /app/

# Создание директорий для статических и медиа файлов
RUN mkdir -p /app/static /app/mediafiles

# Сбор статических файлов Django
RUN python manage.py collectstatic --noinput

EXPOSE 8000

CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]