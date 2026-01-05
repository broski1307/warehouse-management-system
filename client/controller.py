from client.network import ClientNetwork
from common.utils import Validator

class AppController:
    def __init__(self):
        self.network = ClientNetwork()
        self.current_products = []

    def load_data(self):
        """Загрузка списка товаров с сервера"""
        resp = self.network.send_request('get_products')
        if resp.get('status') == 'success':
            self.current_products = resp.get('data', [])
        return self.current_products

    def add_product(self, name, cat, qty, price):
        """Добавление товара с валидацией (Regex из utils)"""
        if not Validator.validate_product_name(name) or not Validator.validate_number(qty):
            return False, "Ошибка валидации данных"
        
        resp = self.network.send_request('add_product', {
            "name": name, 
            "category": cat, 
            "quantity": int(qty), 
            "price": float(price)
        })
        return (resp.get('status') == 'success', resp.get('message', ''))

    def delete_product(self, product_id):
        """
        Удаление товара (Пункт 4.1.6 ТЗ).
        Отправляет запрос на сервер и возвращает результат.
        """
        resp = self.network.send_request('delete_product', {"product_id": product_id})
        return resp.get('status') == 'success'

    def update_quantity(self, product_id, new_qty):
        """Обновление количества товара"""
        resp = self.network.send_request('update_quantity', {
            "product_id": product_id, 
            "quantity": new_qty
        })
        return resp.get('status') == 'success'