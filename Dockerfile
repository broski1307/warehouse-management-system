# Используем легкий образ Python
FROM python:3.10-slim

# Устанавливаем рабочую директорию внутри контейнера
WORKDIR /app

# Копируем только необходимые папки
COPY ./server ./server
COPY ./common ./common

# Открываем порт, на котором работает сервер
EXPOSE 5555

# Команда для запуска сервера
CMD ["python", "-m", "server.server"]