from typing import List
from pydantic import BaseModel
from datetime import datetime

class Visit(BaseModel):
    search_phrase: str
    client_id: int
    datetime: str | datetime
    start_url: str
    watch_ids: List[int]


class Event(BaseModel):
    watch_id: int
    client_id: int
    page_view_id: int
    datetime: str | datetime
    goals_id: List[int]
    url: str