from sqlalchemy import String, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped, mapped_column
from app.database.session import Base


class Record(Base):
    id: Mapped[int] = mapped_column(primary_key=True)
    datetime: Mapped[str] = mapped_column(String, nullable=False)
    enter_page: Mapped[str] = mapped_column(String, nullable=False)


class Request(Base):
    id: Mapped[int] = mapped_column(primary_key=True)
    request_datetime: Mapped[str] = mapped_column(String, nullable=False)

    @classmethod
    async def get_last(cls, database_session: AsyncSession):
        _stmt = select(cls)
        _result = await database_session.execute(_stmt)
        return _result.scalars().first()