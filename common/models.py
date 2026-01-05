# common/models.py
from dataclasses import dataclass

# Используем dataclasses для сокращения шаблонного кода (Python 3.8+)
# Это соответствует требованиям к ООП и модели данных [cite: 293, 315, 326, 336]

@dataclass
class User:
    """Модель пользователя [cite: 315]"""
    username: str
    password_hash: str
    role: str  # 'кладовщик' или 'менеджер склада'
    email: str
    created_at: str
    id: int = None # id может быть None до сохранения в БД

@dataclass
class Product:
    """Модель товара [cite: 326]"""
    name: str
    category: str
    quantity: int
    price: float
    date_added: str
    product_id: int = None

@dataclass
class Operation:
    """Модель операции с товаром [cite: 336]"""
    product_id: int
    operation_type: str # 'добавление', 'списание', 'перемещение'
    quantity: int
    user_id: int
    operation_date: str
    operation_id: int = None