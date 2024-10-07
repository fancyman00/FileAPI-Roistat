from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse

from app.models.analytics import Record
from app.schemas.file import FileRequest
from app.tools.excel import generate_excel_to_stream
from app.tools.responses import excel_streaming_response
from app.database.session import get_session

router = APIRouter(prefix='/files', tags=['Files'])


@router.get("/generate-excel/")
async def generate_excel(payload: FileRequest = Query(...), database_session=Depends(get_session)) -> StreamingResponse:
    data = {
        "Страница входа": [],
        "Запрос": [],
        "Стадия": [],
        "Форма - Имя": [],
        "Форма - Возраст": []
    }
    print(payload)
    records = await Record.get_by(database_session, **payload.model_dump())
    # print(records[0])
    for record in records:
        data["Страница входа"].append(record.enter_page)
        data["Запрос"].append(record.enter_page)
        data["Стадия"].append(record.enter_page)
        data["Форма - Имя"].append(record.enter_page)
        data["Форма - Возраст"].append(record.enter_page)

    return excel_streaming_response(generate_excel_to_stream(data=data), filename='data')
