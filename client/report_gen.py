from fpdf import FPDF
from datetime import datetime
import os
import sys

def resource_path(relative_path):
    """ Получает абсолютный путь к ресурсам, работает для dev и для PyInstaller """
    try:
        # PyInstaller создает временную папку _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class ReportGenerator:
    def __init__(self, lang_dict):
        self.lang = lang_dict

    def generate(self, products):
        pdf = FPDF()
        pdf.add_page()
        
        # ВАЖНО: Используем resource_path для нахождения шрифта в .exe
        font_path = resource_path(os.path.join('client', 'resources', 'fonts', 'DejaVuSans.ttf'))
        
        # Загружаем шрифт
        if os.path.exists(font_path):
            pdf.add_font('DejaVu', '', font_path)
            pdf.set_font('DejaVu', '', 14)
            has_font = True
        else:
            # Если файла нет, используем стандартный Arial (кириллица превратится в знаки вопроса)
            pdf.set_font('Arial', '', 14)
            print(f"Warning: Font file not found at {font_path}")
            has_font = False

        # 1. Заголовок
        pdf.cell(190, 10, txt=self.lang.get('inventory_label', 'Inventory Report'), ln=True, align='C')
        
        # Устанавливаем шрифт для таблицы
        if has_font:
            pdf.set_font('DejaVu', '', 10)
        else:
            pdf.set_font('Arial', '', 10)
        
        date_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        pdf.cell(190, 10, txt=f"Date: {date_str}", ln=True, align='C')
        pdf.ln(10)

        # 2. Шапка таблицы
        pdf.set_fill_color(200, 200, 200)
        pdf.cell(10, 10, "№", 1, 0, 'C', True)
        pdf.cell(60, 10, self.lang.get('name_label', 'Name'), 1, 0, 'C', True)
        pdf.cell(40, 10, self.lang.get('cat_label', 'Category'), 1, 0, 'C', True)
        pdf.cell(25, 10, "Qty", 1, 0, 'C', True)
        pdf.cell(25, 10, "Price", 1, 0, 'C', True)
        pdf.cell(30, 10, "Total", 1, 1, 'C', True)

        # 3. Данные
        total_sum = 0
        total_qty = 0
        for i, p in enumerate(products, 1):
            qty = p.get('quantity', 0)
            price = p.get('price', 0.0)
            item_total = qty * price
            total_sum += item_total
            total_qty += qty
            
            pdf.cell(10, 10, str(i), 1)
            pdf.cell(60, 10, str(p.get('name', '')), 1)
            pdf.cell(40, 10, str(p.get('category', '')), 1)
            pdf.cell(25, 10, str(qty), 1)
            pdf.cell(25, 10, f"{price:.2f}", 1)
            pdf.cell(30, 10, f"{item_total:.2f}", 1, 1)

        # 4. Итого
        pdf.ln(5)
        if has_font:
            pdf.set_font('DejaVu', '', 12)
        else:
            pdf.set_font('Arial', '', 12)
        
        pdf.cell(135, 10, "TOTAL:", 0, 0, 'R')
        pdf.cell(25, 10, str(total_qty), 1, 0, 'C')
        pdf.cell(30, 10, f"{total_sum:.2f}", 1, 1, 'C')

        # Сохранение файла рядом с .exe
        filename = f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        pdf.output(filename)
        return filename