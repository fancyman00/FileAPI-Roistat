from datetime import datetime
from sqlalchemy import String, select, DateTime, desc, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped, mapped_column
from app.database.session import Base


class Record(Base):
    id: Mapped[int] = mapped_column(primary_key=True)
    date_time: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    enter_page: Mapped[str] = mapped_column(String, nullable=False)
    order_page: Mapped[str] = mapped_column(String, nullable=True)
    request: Mapped[str] = mapped_column(String, nullable=False)
    status: Mapped[str] = mapped_column(String, nullable=False)
    order_id: Mapped[str] = mapped_column(String, nullable=False)
    client_id: Mapped[int] = mapped_column(String, nullable=False)
    client_name: Mapped[str] = mapped_column(String, nullable=True)
    client_email: Mapped[str] = mapped_column(String, nullable=True)
    client_phone: Mapped[str] = mapped_column(String, nullable=True)

    @classmethod
    async def get_last(cls, database_session: AsyncSession):
        _stmt = select(cls).order_by(desc('date_time')).limit(1)
        _result = await database_session.execute(_stmt)
        return _result.scalar()

    @classmethod
    async def get_by(
            cls,
            database_session: AsyncSession,
            date: datetime = None,
            end_date: datetime = None,
            limit: int = 10000,
            offset: int = None
    ):
        _stmt = select(cls)

        # Фильтрация по диапазону дат
        if date and end_date:
            _stmt = _stmt.where(and_(cls.date_time >= date, cls.date_time <= end_date))
        elif date:
            _stmt = _stmt.where(cls.date_time >= date)
        elif end_date:
            _stmt = _stmt.where(cls.date_time <= end_date)

        # Установка лимита и смещения если они указаны
        if limit is not None:
            _stmt = _stmt.limit(limit)
        if offset is not None:
            _stmt = _stmt.offset(offset)

        _result = await database_session.execute(_stmt)
        return _result.scalars().all()
