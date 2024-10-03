from io import BytesIO
from typing import Any

from openpyxl.styles import Alignment, Border, Side
from openpyxl.utils import get_column_letter

import pandas as pd

SHEET_NAME = 'Data'
ENGINE = 'openpyxl'
NO_BORDER = Border(
    left=Side(border_style=None),
    right=Side(border_style=None),
    top=Side(border_style=None),
    bottom=Side(border_style=None)
)
ALIGMENT = Alignment(vertical='center', horizontal='left', indent=1)


def generate_excel_to_stream(data: dict) -> BytesIO:
    """Принимает dict. Возвращает буфер байтов для отправки клиенту"""

    # Если data пустой словарь, выдаст пустой документ (без ошибок)
    df = pd.DataFrame(data)

    # Создаем объект в памяти
    output = BytesIO()

    # Записываем данные в Excel
    with pd.ExcelWriter(output, engine=ENGINE) as writer:
        df.to_excel(writer, index=False, sheet_name=SHEET_NAME)
        set_width(writer.sheets[SHEET_NAME])
        set_height(writer.sheets[SHEET_NAME])
    # Перематываем объект в памяти в начало (Обазятельно)
    output.seek(0)

    return output


def set_width(worksheet: Any) -> None:
    """Принимает лист excel. Настраивает шириину колонки по максимальному содержимому + отступ"""
    for col_num, column in enumerate(worksheet.columns, 1):
        max_length = 0
        for cell in column:
            try:
                max_length = max(max_length, len(str(cell.value)))
            except:
                pass
        # Задаем ширину колонки с небольшим запасом
        worksheet.column_dimensions[get_column_letter(col_num)].width = max_length + 5


def set_height(worksheet: Any) -> None:
    """Принимает лист excel. Настраивает высоту строки по максимальному содержимому + отступ"""
    for row_num, row in enumerate(worksheet.iter_rows(), 1):
        max_height = 1
        for cell in row:
            cell.alignment = ALIGMENT
            cell.border = NO_BORDER
            if cell.value:
                lines = str(cell.value).split("\n")
                max_height = max(max_height, len(lines))
        # Устанавливаем высоту строки с небольшим запасом
        worksheet.row_dimensions[row_num].height = max_height * 15 + 5  # 15 - базовая высота строки
