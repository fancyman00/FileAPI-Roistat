from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from app.tools.excel import generate_excel_to_stream
from app.tools.responses import excel_streaming_response

router = APIRouter(prefix='/files', tags=['Files'])


@router.get("/generate-excel/")
def generate_excel() -> StreamingResponse:
    # Создаем данные для таблицы
    data = {
        "Страница входа": ["Главная", "Купить BMW"],
        "Запрос": ["Купить машину", "Купить машину"],
        "Стадия": ["Не купил", "Купил"],
        "Форма - Имя": ["Иван", "Мария"],
        "Форма - Возраст": [25, 30]
    }

    # Возвращаем Excel файл в качестве ответа
    return excel_streaming_response(generate_excel_to_stream(data=data), filename='data')
