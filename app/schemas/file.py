from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, model_validator, Extra


class FileRequest(BaseModel):
    date: Optional[datetime] = Field(
        None,
        title="Data fetch date start filter",
        description="Data fetch date start filter",
        examples=["2022-10-11T21:00:00.000Z"],
    )
    end_date: Optional[datetime] = Field(
        None,
        title="Data fetch date end filter",
        description="Data fetch date end filter",
        examples=["2025-10-11T21:00:00.000Z"],
    )
    limit: Optional[int] = Field(
        None,
        title="Data fetch records count limit",
        description="Data fetch records count limit",
        examples=[10000],
    )
    offset: Optional[int] = Field(
        None,
        title="Data fetch offset",
        description="Data fetch offset",
        examples=[10000],
    )

    class Config:
        extra = Extra.forbid  # Отключение дополнительных полей

    @model_validator(mode='before')
    def validate_fields(cls, values):
        # Парсинг и проверка формата
        date_format = "%Y-%m-%dT%H:%M:%S.%fZ"
        date_str = values.get("date")
        end_date_str = values.get("end_date")

        if date_str is not None:
            try:
                parsed_date = datetime.strptime(date_str, date_format)
                values["date"] = parsed_date
            except ValueError:
                raise ValueError('date must be in format "%Y-%m-%dT%H:%M:%S.%fZ"')

        if end_date_str is not None:
            try:
                parsed_end_date = datetime.strptime(end_date_str, date_format)
                values["end_date"] = parsed_end_date
            except ValueError:
                raise ValueError('end_date must be in format "%Y-%m-%dT%H:%M:%S.%fZ"')

            # Проверка, если end_date ранее date
            if date_str is not None and parsed_end_date < values["date"]:
                raise ValueError('end_date must be greater than or equal to date')

        return values
