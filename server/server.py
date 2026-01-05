# server/server.py
import socket
import threading
import sys
import os

# Добавляем корневую папку в путь, чтобы видеть модули
sys.path.append(os.getcwd())

from server.database import DatabaseManager
from server.handlers import RequestHandler
from server.logger import logger

# Конфигурация
HOST = '0.0.0.0' # Слушаем все интерфейсы
PORT = 5555
DB_FILE = 'warehouse.db'

class Server:
    def __init__(self):
        self.db_manager = DatabaseManager(DB_FILE)
        self.handler = RequestHandler(self.db_manager)
        # Создаем администратора по умолчанию, если база пустая
        self._ensure_admin()

    def _ensure_admin(self):
        # Проверяем, есть ли уже такой юзер
        if not self.db_manager.get_user_by_username('admin'):
            from common.models import User
            # Создаем объект пользователя
            admin_user = User(
                username='admin', 
                password_hash='admin', 
                role='manager',
                email='admin@storage.com',
                created_at='2026-01-05'
            )
            self.db_manager.add_user(admin_user)
            logger.info("Пользователь admin создан успешно!")

    def handle_client(self, conn, addr):
        """Работа с одним клиентом в отдельном потоке (Пункт 4.1.2 ТЗ)"""
        logger.info(f"Новое подключение: {addr}")
        try:
            while True:
                data = conn.recv(4096)
                if not data:
                    break 
                
                request_str = data.decode('utf-8')
                # Здесь Handler распознает 'update_quantity' и вызовет нужную функцию
                response_str = self.handler.handle_request(request_str)
                
                conn.sendall(response_str.encode('utf-8'))
        except ConnectionResetError:
            logger.warning(f"Соединение разорвано клиентом: {addr}")
        except Exception as e:
            logger.error(f"Ошибка в потоке клиента: {e}")
        finally:
            conn.close()
            logger.info(f"Соединение закрыто: {addr}")

    def start(self):
        """Запуск сервера (Многопоточность согласно ТЗ)"""
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.bind((HOST, PORT))
        server_socket.listen(5)
        logger.info(f"Сервер запущен на {HOST}:{PORT}")

        try:
            while True:
                conn, addr = server_socket.accept()
                # Для каждого клиента запускаем поток (Параллельная обработка)
                client_thread = threading.Thread(target=self.handle_client, args=(conn, addr))
                client_thread.daemon = True 
                client_thread.start()
        except KeyboardInterrupt:
            logger.info("Остановка сервера пользователем...")
        finally:
            server_socket.close()

if __name__ == "__main__":
    server = Server()
    server.start()