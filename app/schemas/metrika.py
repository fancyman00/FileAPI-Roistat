from typing import List
from pydantic import BaseModel
from datetime import datetime


class Visit(BaseModel):
    search_phrase: str | None
    client_id: int | None
    datetime: str | datetime
    start_url: str | None
    watch_ids: List[int]


class Event(BaseModel):
    watch_id: int | None
    client_id: int | None
    page_view_id: int | None
    datetime: str | datetime
    goals_id: List[int]
    url: str
