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
ALIGNMENT = Alignment(vertical='center', horizontal='left', indent=1)


def generate_excel_to_stream(data: dict) -> BytesIO:
    """Accepts a dictionary and returns a byte buffer to be sent to the client"""

    # If data is an empty dictionary, return an empty document (without errors)
    df = pd.DataFrame(data)

    # Create an in-memory object
    output = BytesIO()

    # Write data to Excel
    with pd.ExcelWriter(output, engine=ENGINE) as writer:
        df.to_excel(writer, index=False, sheet_name=SHEET_NAME)
        set_width(writer.sheets[SHEET_NAME])
        set_height(writer.sheets[SHEET_NAME])

    # Rewind the in-memory object to the beginning (mandatory)
    output.seek(0)

    return output


def set_width(worksheet: Any) -> None:
    """Accepts an Excel sheet. Adjusts column width based on maximum content length + indentation"""
    for col_num, column in enumerate(worksheet.columns, 1):
        max_length = 0
        for cell in column:
            try:
                max_length = max(max_length, len(str(cell.value)))
            except:
                pass
        # Set column width with a small margin
        worksheet.column_dimensions[get_column_letter(col_num)].width = max_length + 5


def set_height(worksheet: Any) -> None:
    """Accepts an Excel sheet. Adjusts row height based on maximum content length + indentation"""
    for row_num, row in enumerate(worksheet.iter_rows(), 1):
        max_height = 1
        for cell in row:
            cell.alignment = ALIGNMENT
            cell.border = NO_BORDER
            if cell.value:
                lines = str(cell.value).split("\n")
                max_height = max(max_height, len(lines))
        # Set row height with a small margin
        worksheet.row_dimensions[row_num].height = max_height * 15 + 5  # 15 - base row height