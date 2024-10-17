import asyncio
from datetime import datetime, timezone, timedelta

from app.config import get_config
from app.database.session import AsyncSessionFactory
from app.models.analytics import Record
from app.services.metrika import get_all_metrika_logs
from app.services.roistat import get_all_roistat_orders
from app.tools.format import roistat_str_to_datetime, roistat_datetime_to_metrika_date

settings = get_config()


async def get_last_datetime():
    datetime_filter = None
    async with AsyncSessionFactory() as session:
        request = await Record.get_last(session)
        if request:
            datetime_filter = request.datetime
    return datetime_filter


async def add_records(roistat_orders, metrika_logs):
    async with AsyncSessionFactory() as session:
        try:
            for item in roistat_orders:
                if item['visit']:
                    request = metrika_logs[
                        (item['client_id']),
                        roistat_datetime_to_metrika_date(item['update_date'] or item['creation_date'])
                    ]
                    if request:
                        record = Record(
                            datetime=roistat_str_to_datetime(item['update_date'] or item['creation_date']),
                            enter_page=item['visit']['landing_page'],
                            status=item['status']['name'],
                            order_id=item['id'],
                            client_id=item['client_id']
                        )
                    await record.save_or_update(session, order_id=item['id'])
            await session.commit()
        except Exception as e:
            raise e


async def task():
    try:
        datetime_filter = await get_last_datetime()  # last datetime in db
        request_datetime = datetime.now(tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%S%z")
        filters = []
        if datetime_filter:
            filters.append(["update_date", ">", datetime_filter.strftime("%Y-%m-%dT%H:%M:%S%z")])
        else:
            filters.append(["update_date", ">", (datetime.now(tz=timezone.utc) - timedelta(days=30)).strftime("%Y-%m-%dT%H:%M:%S%z")])
        filters.append(["update_date", "<", request_datetime])

        # Metrica API date2 must be < today
        date1 = datetime.strptime(roistat_datetime_to_metrika_date(filters[0][2]), '%Y-%m-%d')
        date2 = datetime.strptime(roistat_datetime_to_metrika_date(filters[1][2]), '%Y-%m-%d') - timedelta(days=1)

        metrika_logs, roistat_orders = await asyncio.gather(get_all_metrika_logs(date1, date2),
                                                            get_all_roistat_orders(filters))
        print(f'Get {len(metrika_logs)} metrika_logs  and  {len(roistat_orders)} roistat_orders')
        await add_records(roistat_orders=roistat_orders, metrika_logs=metrika_logs)

    except Exception as e:
        print(f'CRONJOB ERROR: {e}')
