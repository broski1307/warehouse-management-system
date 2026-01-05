import json

class RequestHandler:
    def __init__(self, db):
        self.db = db

    def handle_request(self, request_str):
        try:
            req = json.loads(request_str)
            action = req.get('action')
            data = req.get('data', {})

            if action == 'login':
                user = self.db.get_user_by_username(data.get('username'))
                if user and user['password_hash'] == data.get('password'):
                    return json.dumps({"status": "success", "role": user['role']})
                return json.dumps({"status": "error", "message": "Auth failed"})
            
            elif action == 'get_products':
                # Обязательно используем fetch_all, чтобы получить список словарей
                products = self.db.fetch_all("SELECT * FROM products")
                return json.dumps({"status": "success", "data": products})

            elif action == 'add_product':
                query = "INSERT INTO products (name, category, quantity, price) VALUES (?, ?, ?, ?)"
                self.db.execute_query(query, (data['name'], data['category'], data['quantity'], data['price']))
                # Логируем добавление
                self.db.execute_query("INSERT INTO history (action_type, details) VALUES (?, ?)", 
                                    ("ADD", f"Добавлен товар: {data['name']} ({data['quantity']} шт.)"))
                return json.dumps({"status": "success"})

            elif action == 'update_quantity':
                # Сначала узнаем старое количество для истории
                old_data = self.db.fetch_all("SELECT quantity, name FROM products WHERE product_id = ?", (data['product_id'],))
                if old_data:
                    old_qty = old_data[0]['quantity']
                    p_name = old_data[0]['name']
                    self.db.execute_query("UPDATE products SET quantity = ? WHERE product_id = ?", (data['quantity'], data['product_id']))
                    # Логируем изменение
                    self.db.execute_query("INSERT INTO history (action_type, details) VALUES (?, ?)", 
                                        ("UPDATE", f"Товар '{p_name}': {old_qty} -> {data['quantity']}"))
                return json.dumps({"status": "success"})

            elif action == 'delete_product':
                # Узнаем имя перед удалением
                prod = self.db.fetch_all("SELECT name FROM products WHERE product_id = ?", (data['product_id'],))
                p_name = prod[0]['name'] if prod else "Unknown"
                self.db.execute_query("DELETE FROM products WHERE product_id = ?", (data['product_id'],))
                # Логируем удаление
                self.db.execute_query("INSERT INTO history (action_type, details) VALUES (?, ?)", 
                                    ("DELETE", f"Удален товар: {p_name}"))
                return json.dumps({"status": "success"})

            # НОВЫЙ ЭКШН: Получение истории
            elif action == 'get_history':
                logs = self.db.fetch_all("SELECT * FROM history ORDER BY timestamp DESC")
                return json.dumps({"status": "success", "data": logs})

            # Если пришло неизвестное действие
            return json.dumps({"status": "error", "message": f"Unknown action: {action}"})

        except Exception as e:
            # Если произошла любая ошибка, возвращаем её в JSON, а не None
            return json.dumps({"status": "error", "message": str(e)})