import asyncio
from datetime import datetime, timedelta

from app.config import get_config
from app.database.session import AsyncSessionFactory
from app.models.analytics import Record
from app.services.metrika import get_all_metrika_logs
from app.services.roistat import get_all_roistat_orders, get_roistat_order_info
from app.tools.format import roistat_str_to_datetime, round_str_datetime

settings = get_config()


async def get_last_datetime():
    async with AsyncSessionFactory() as session:
        request = await Record.get_last(session)
        datetime_filter = request.datetime if request else None
    return datetime_filter


async def add_records(roistat_orders, metrika_logs) -> None:
    async with AsyncSessionFactory() as session:
        try:
            for item in roistat_orders:
                if item['visit']:
                    metrika_client_id = item['visit']['metrika_client_id']
                    visit_date = round_str_datetime(item['visit']['date'], "%Y-%m-%dT%H:%M:%S%z")
                    request = metrika_logs.get((metrika_client_id, visit_date), None)
                    if request:
                        full_order_info = await get_roistat_order_info(item['id'])
                        record = Record(
                            datetime=roistat_str_to_datetime(item['update_date'] or item['creation_date']),
                            enter_page=item['visit']['landing_page'],
                            status=full_order_info['order']['status_name'],
                            order_id=item['id'],
                            client_id=item['client_id'],
                            request=request,
                            client_name=full_order_info['order']['client_name']
                        )
                        await record.save_or_update(session, order_id=item['id'])
            await session.commit()
        except Exception as e:
            raise e


async def task() -> None:
    try:
        counters = [74777590, 62401924, 87639453, 35641895, 62573437]  # TODO: remove from

        date_end = datetime.today() - timedelta(days=1)
        date_start = await get_last_datetime() or (date_end - timedelta(days=60))

        metrika_logs, roistat_orders = await asyncio.gather(
            get_all_metrika_logs(date_start=date_start, date_end=date_end, counters=counters),
            get_all_roistat_orders(date_start=date_start, date_end=date_end)
        )
        await add_records(roistat_orders=roistat_orders, metrika_logs=metrika_logs)

    except Exception as e:
        print(f'CRONJOB ERROR: {e}')
