from datetime import datetime
from sqlalchemy import String, select, DateTime, desc, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped, mapped_column
from app.database.session import Base


class Record(Base):
    id: Mapped[int] = mapped_column(primary_key=True)
    datetime: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    enter_page: Mapped[str] = mapped_column(String, nullable=False)

    @classmethod
    async def get_last(cls, database_session: AsyncSession):
        _stmt = select(cls).order_by(desc('datetime')).limit(1)
        _result = await database_session.execute(_stmt)
        return _result.scalar()

    @classmethod
    async def get_by(
            cls,
            database_session: AsyncSession,
            start_date: datetime = None,
            end_date: datetime = None,
            limit: int = None,
            offset: int = None
    ):
        _stmt = select(cls)

        # Фильтрация по диапазону дат
        if start_date and end_date:
            _stmt = _stmt.where(and_(cls.datetime >= start_date, cls.datetime <= end_date))
        elif start_date:
            _stmt = _stmt.where(cls.datetime >= start_date)
        elif end_date:
            _stmt = _stmt.where(cls.datetime <= end_date)

        # Установка лимита и смещения если они указаны
        if limit is not None:
            _stmt = _stmt.limit(limit)
        if offset is not None:
            _stmt = _stmt.offset(offset)

        _result = await database_session.execute(_stmt)
        return _result.scalars().all()