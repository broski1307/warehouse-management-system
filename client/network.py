# client/network.py
import socket
import json

class ClientNetwork:
    """Класс для сетевого взаимодействия по протоколу TCP [cite: 101]"""
    def __init__(self, host='127.0.0.1', port=5555):
        self.host = host
        self.port = port

    def send_request(self, action, data=None):
        """Отправка JSON-запроса на сервер """
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.connect((self.host, self.port))
                # Формируем сообщение согласно ТЗ [cite: 263, 273]
                request = {"action": action, "data": data or {}}
                s.sendall(json.dumps(request).encode('utf-8'))
                
                response = s.recv(8192).decode('utf-8')
                return json.loads(response)
        except Exception as e:
            return {"status": "error", "message": str(e)}