from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse

# from app.models.analytics import Record
from app.schemas.file import FileRequest
from app.tools.excel import generate_excel_to_stream
from app.tools.responses import excel_streaming_response
from app.database.session import get_session

router = APIRouter(prefix='/files', tags=['Files'])


@router.get("/generate-excel/")
async def generate_excel(payload: FileRequest = Query(...), database_session=Depends(get_session)) -> StreamingResponse:
    data = {
        "Страница входа": [],
        "Страница заказа": [],
        "Запрос": [],
        "Стадия": [],
        "Имя": [],
    }
    # records = await Record.get_by(database_session, **payload.model_dump())
    # for record in records:
    #     data["Страница входа"].append(record.enter_page)
    #     data["Страница заказа"].append(record.order_page)
    #     data["Запрос"].append(record.request)
    #     data["Стадия"].append(record.status)
    #     data["Имя"].append(record.client_name)

    return excel_streaming_response(generate_excel_to_stream(data=data), filename='data')
