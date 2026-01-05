import customtkinter as ctk
import json
from client.network import ClientNetwork
from client.main_window import MainWindow
import sys
import os

def resource_path(relative_path):
    """ Получает абсолютный путь к ресурсам, работает для dev и для PyInstaller """
    try:
        # PyInstaller создает временную папку _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class LoginWindow(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.network = ClientNetwork()
        
        self.title("WMS Login")
        self.geometry("400x500")
        
        # Значение по умолчанию
        self.current_lang = "Русский"
        self.load_lang_data()
        
        self.setup_ui()

    def load_lang_data(self):
        """Загрузка перевода для окна логина с учетом путей PyInstaller"""
        code = "ru" if self.current_lang == "Русский" else "en"
        
        # ВАЖНОЕ ИЗМЕНЕНИЕ ТУТ: оборачиваем путь в resource_path
        relative_path = f'client/resources/lang_{code}.json'
        absolute_path = resource_path(relative_path)
        
        try:
            with open(absolute_path, 'r', encoding='utf-8') as f:
                self.lang_data = json.load(f)
        except Exception as e:
            print(f"Error loading lang from {absolute_path}: {e}")
            # Фоллбек ключи, чтобы не было пустых кнопок при ошибке
            self.lang_data = {
                "login_title": "Login System", 
                "login_btn": "Sign In", 
                "lang_label": "Select Language"
            }

    def setup_ui(self):
        # Очистка текущего UI перед перерисовкой (для смены языка)
        for widget in self.winfo_children():
            widget.destroy()

        self.label_title = ctk.CTkLabel(
            self, 
            text=self.lang_data.get('login_title', 'Login'), 
            font=("Arial", 24, "bold")
        )
        self.label_title.pack(pady=40)

        # Выбор языка
        ctk.CTkLabel(self, text=self.lang_data.get('lang_label', 'Language')).pack()
        self.lang_menu = ctk.CTkOptionMenu(
            self, 
            values=["Русский", "English"], 
            command=self.change_lang
        )
        self.lang_menu.set(self.current_lang)
        self.lang_menu.pack(pady=10)

        # Поля ввода
        self.entry_user = ctk.CTkEntry(self, placeholder_text="Username", width=250)
        self.entry_user.pack(pady=10)

        self.entry_pass = ctk.CTkEntry(self, placeholder_text="Password", show="*", width=250)
        self.entry_pass.pack(pady=10)

        # Кнопка входа
        self.btn_login = ctk.CTkButton(
            self, 
            text=self.lang_data.get('login_btn', 'Login'), 
            command=self.login
        )
        self.btn_login.pack(pady=30)

    def change_lang(self, choice):
        self.current_lang = choice
        self.load_lang_data()
        self.setup_ui()

    def login(self):
        username = self.entry_user.get()
        password = self.entry_pass.get()
        
        response = self.network.send_request('login', {
            'username': username,
            'password': password
        })
        
        if response.get('status') == 'success':
            role = response.get('role')
            self.withdraw()
            # Важно: в MainWindow тоже нужно будет использовать resource_path для загрузки ресурсов!
            MainWindow(self, role, self.current_lang)
        else:
            print("Login failed")

if __name__ == "__main__":
    app = LoginWindow()
    app.mainloop()