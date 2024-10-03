from io import BytesIO

from fastapi.responses import StreamingResponse


def excel_streaming_response(data: bytes | str | BytesIO, filename: str) -> StreamingResponse:
    """filename без расширения файла"""
    return StreamingResponse(data, media_type=f"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                             headers={"Content-Disposition": f'attachment;filename={filename}.xlsx'})
