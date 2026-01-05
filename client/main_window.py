import customtkinter as ctk
import json
import os
import platform
import pickle
import sys
from client.network import ClientNetwork
from client.controller import AppController
from client.report_gen import ReportGenerator

def resource_path(relative_path):
    """ Получает абсолютный путь к ресурсам, работает для dev и для PyInstaller """
    try:
        # PyInstaller создает временную папку _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class MainWindow(ctk.CTkToplevel):
    def __init__(self, parent, role, lang_name):
        super().__init__(parent)
        
        self.controller = AppController()
        self.network = ClientNetwork()
        self.role = role
        self.lang_name = lang_name
        
        # Загружаем выбранный язык (теперь с корректным путем)
        self.load_lang()
        
        self.title("Warehouse System")
        self.geometry("1000x700")
        self.protocol("WM_DELETE_WINDOW", self.on_close)
        
        self.setup_ui()
        self.refresh_data()

    def load_lang(self):
        """Загрузка словаря из JSON с использованием resource_path"""
        code = "ru" if self.lang_name == "Русский" else "en"
        # Оборачиваем путь в функцию для работы внутри .exe
        path = resource_path(f'client/resources/lang_{code}.json')
        
        try:
            with open(path, 'r', encoding='utf-8') as f:
                self.lang = json.load(f)
        except Exception as e:
            print(f"Error loading lang file at {path}: {e}")
            # Аварийный словарь, чтобы кнопки не были пустыми
            self.lang = {
                "refresh": "Refresh", 
                "add_prod": "Add", 
                "export_btn": "Export",
                "search_placeholder": "Search...",
                "inventory_label": "Inventory",
                "edit_qty_title": "Edit Quantity",
                "save_btn": "Save",
                "add_title": "Add Product",
                "name_label": "Name",
                "cat_label": "Category",
                "qty_label": "Quantity",
                "price_label": "Price",
                "error_val": "Invalid data"
            }

    def setup_ui(self):
        # Боковая панель
        self.sidebar = ctk.CTkFrame(self, width=220, corner_radius=0)
        self.sidebar.pack(side="left", fill="y", padx=0, pady=0)

        ctk.CTkButton(self.sidebar, text="📄 PDF Report", fg_color="#5D3FD3", 
                      command=self.create_pdf_report).pack(pady=10, padx=20)

        ctk.CTkButton(self.sidebar, text="📜 История изменений", 
                      command=self.open_history_window).pack(pady=10, padx=20)
        
        ctk.CTkLabel(self.sidebar, text="WMS v1.0", font=("Arial", 20, "bold")).pack(pady=30)

        # Кнопки с использованием словаря локализации
        ctk.CTkButton(self.sidebar, text=self.lang.get('refresh', 'Refresh'), 
                      command=self.refresh_data).pack(pady=10, padx=20)
        
        if self.role == 'manager':
            ctk.CTkButton(self.sidebar, text=self.lang.get('add_prod', 'Add'), 
                          fg_color="green", hover_color="#228B22",
                          command=self.open_add_window).pack(pady=10, padx=20)
        
        ctk.CTkButton(self.sidebar, text=self.lang.get('export_btn', 'Export'), fg_color="gray30",
                      command=self.export_data).pack(pady=10, padx=20)

        # Верхняя панель поиска
        self.top_bar = ctk.CTkFrame(self, height=60, corner_radius=0)
        self.top_bar.pack(side="top", fill="x", padx=10, pady=10)

        self.search_entry = ctk.CTkEntry(self.top_bar, placeholder_text=self.lang.get('search_placeholder', 'Search'), width=400)
        self.search_entry.pack(side="left", padx=20, pady=10)
        self.search_entry.bind("<KeyRelease>", lambda e: self.filter_products())

        # Список товаров
        self.scrollable_frame = ctk.CTkScrollableFrame(self, label_text=self.lang.get('inventory_label', 'Inventory'))
        self.scrollable_frame.pack(side="right", fill="both", expand=True, padx=10, pady=10)

    def display_products(self, product_list):
        """Отрисовка списка товаров с цветовой индикацией остатков"""
        h_frame = ctk.CTkFrame(self.scrollable_frame, fg_color="gray30")
        h_frame.pack(fill="x", pady=5)
        ctk.CTkLabel(h_frame, text=self.lang.get('table_header', 'Product | Cat | Qty | Price'), 
                      font=("Arial", 12, "bold")).pack(side="left", padx=10)

        for p in product_list:
            f = ctk.CTkFrame(self.scrollable_frame)
            f.pack(fill="x", pady=2, padx=5)
            
            qty = p['quantity']
            if qty == 0:
                status_color = "#808080"
            elif qty < 5:
                status_color = "#FF4C4C"
            elif qty <= 10:
                status_color = "#FFA500"
            else:
                status_color = "#2ECC71"

            info_text = f"{p['name']} | {p['category']} | {qty} {self.lang.get('qty_unit', 'шт.')} | {p['price']} BYN"
            
            ctk.CTkLabel(
                f, 
                text=info_text, 
                font=("Courier", 13, "bold"), 
                text_color=status_color
            ).pack(side="left", padx=15)
            
            if self.role == 'manager':
                btn_del = ctk.CTkButton(f, text="🗑", width=30, fg_color="#cc3300", hover_color="#990000",
                                        command=lambda x=p['product_id']: self.confirm_delete(x))
                btn_del.pack(side="right", padx=5)
                
                btn_edit = ctk.CTkButton(f, text="±", width=30, 
                                         command=lambda x=p: self.open_edit_qty(x))
                btn_edit.pack(side="right", padx=5)

    def refresh_data(self):
        for w in self.scrollable_frame.winfo_children(): w.destroy()
        self.products = self.controller.load_data()
        self.display_products(self.products)

    def filter_products(self):
        query = self.search_entry.get().lower()
        filtered = [p for p in self.products if query in p['name'].lower() or query in p['category'].lower()]
        for w in self.scrollable_frame.winfo_children(): w.destroy()
        self.display_products(filtered)

    def confirm_delete(self, product_id):
        if self.controller.delete_product(product_id):
            self.refresh_data()

    def open_edit_qty(self, prod):
        dialog = ctk.CTkToplevel(self)
        dialog.title(self.lang.get('edit_qty_title', 'Edit'))
        dialog.geometry("300x200")
        dialog.attributes("-topmost", True)
        dialog.grab_set()

        ctk.CTkLabel(dialog, text=f"{prod['name']}", font=("Arial", 14, "bold")).pack(pady=10)
        entry = ctk.CTkEntry(dialog, width=150)
        entry.pack(pady=5)
        entry.insert(0, str(prod['quantity']))

        def save():
            val = entry.get()
            if val.isdigit():
                self.network.send_request('update_quantity', {"product_id": prod['product_id'], "quantity": int(val)})
                dialog.destroy()
                self.refresh_data()
        
        ctk.CTkButton(dialog, text=self.lang.get('save_btn', 'Save'), command=save).pack(pady=20)

    def open_add_window(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title(self.lang.get('add_title', 'Add'))
        dialog.geometry("350x480")
        dialog.attributes("-topmost", True)
        dialog.grab_set()

        form = ctk.CTkFrame(dialog, fg_color="transparent")
        form.pack(padx=20, pady=20, fill="both", expand=True)

        ctk.CTkLabel(form, text=self.lang.get('name_label', 'Name')).pack(anchor="w")
        name_e = ctk.CTkEntry(form, width=280); name_e.pack(pady=5)
        
        ctk.CTkLabel(form, text=self.lang.get('cat_label', 'Category')).pack(anchor="w")
        cat_e = ctk.CTkEntry(form, width=280); cat_e.pack(pady=5)
        
        ctk.CTkLabel(form, text=self.lang.get('qty_label', 'Quantity')).pack(anchor="w")
        qty_e = ctk.CTkEntry(form, width=280); qty_e.pack(pady=5)
        
        ctk.CTkLabel(form, text=self.lang.get('price_label', 'Price')).pack(anchor="w")
        price_e = ctk.CTkEntry(form, width=280); price_e.pack(pady=5)

        def save():
            success, msg = self.controller.add_product(name_e.get(), cat_e.get(), qty_e.get(), price_e.get())
            if success:
                dialog.destroy()
                self.refresh_data()
            else:
                error_lbl = ctk.CTkLabel(form, text=self.lang.get('error_val', 'Error'), text_color="red")
                error_lbl.pack()

        ctk.CTkButton(form, text=self.lang.get('save_btn', 'Save'), fg_color="green", command=save).pack(pady=25, fill="x")

    def export_data(self):
        try:
            with open("warehouse_export.dat", "wb") as f:
                pickle.dump(self.products, f)
            print("Export done.")
        except:
            print("Export failed.")

    def on_close(self):
        self.master.destroy()

    def open_history_window(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title("История изменений склада")
        dialog.geometry("600x400")
        dialog.attributes("-topmost", True)

        scroll_h = ctk.CTkScrollableFrame(dialog, label_text="Журнал событий")
        scroll_h.pack(fill="both", expand=True, padx=10, pady=10)

        response = self.network.send_request('get_history')
        if response.get('status') == 'success':
            logs = response.get('data', [])
            for entry in logs:
                color = "white"
                if entry['action_type'] == "ADD": color = "#2ecc71"
                if entry['action_type'] == "DELETE": color = "#e74c3c"
                if entry['action_type'] == "UPDATE": color = "#3498db"

                row = ctk.CTkFrame(scroll_h, fg_color="transparent")
                row.pack(fill="x", pady=2)
                
                time_str = entry['timestamp'].split('.')[0]
                text = f"[{time_str}] {entry['details']}"
                ctk.CTkLabel(row, text=text, text_color=color, font=("Consolas", 12)).pack(side="left")

    def create_pdf_report(self):
        gen = ReportGenerator(self.lang)
        filename = gen.generate(self.products)

        if platform.system() == "Windows":
            os.startfile(filename)
        elif platform.system() == "Darwin":
            os.system(f"open {filename}")
        else:
            os.system(f"xdg-open {filename}")