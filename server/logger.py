# server/logger.py
import logging
import os

# Создаем папку для логов, если её нет
if not os.path.exists('server/logs'):
    os.makedirs('server/logs')

def setup_logger(name='WarehouseServer', log_file='server/logs/server.log'):
    """Настройка логгера для записи в файл и консоль"""
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)

    # Формат записи: Время - Уровень - Сообщение
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')

    # Запись в файл
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    # Вывод в консоль
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    return logger

# Создаем глобальный объект логгера
logger = setup_logger()