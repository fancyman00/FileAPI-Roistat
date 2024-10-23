import asyncio
import logging
from datetime import datetime, timedelta, timezone
# from typing import Dict

from app.config import get_config
# from app.database.session import AsyncSessionFactory
# from app.models.analytics import Record
# from app.schemas.metrika import Visit
from app.services.metrika import get_all_metrika_logs, get_metrika_visits, get_metrika_events
from app.services.roistat import get_all_roistat_orders, get_roistat_order_info
# from app.tools.format import roistat_str_to_datetime, round_str_datetime

settings = get_config()


# async def get_last_date():
#     async with AsyncSessionFactory() as session:
#         request = await Record.get_last(session)
#         datetime_filter = request.date_time if request else None
#         if datetime_filter:
#             datetime_filter = datetime_filter.date()
#     return datetime_filter

#
# async def add_records(roistat_orders, metrika_logs: Dict[tuple, Visit]) -> None:
#     async with AsyncSessionFactory() as session:
#         try:
#             for item in roistat_orders:
#                 if item['visit']:
#                     metrika_client_id = item['visit']['metrika_client_id']
#                     visit_date = round_str_datetime(item['visit']['date'], "%Y-%m-%dT%H:%M:%S%z")
#                     log = metrika_logs.get((metrika_client_id, visit_date), None)
#                     if log:
#                         full_order_info = await get_roistat_order_info(item['id'])
#                         record = Record(
#                             datetime=roistat_str_to_datetime(item['update_date'] or item['creation_date']),
#                             enter_page=item['visit']['landing_page'],
#                             order_page=item['page'],
#                             status=full_order_info['order']['status_name'],
#                             order_id=item['id'],
#                             client_id=item['client_id'],
#                             request=log.search_phrase,
#                             client_name=full_order_info['order']['client_name']
#                         )
#                         await record.save_or_update(session, order_id=item['id'])
#             await session.commit()
#         except Exception as e:
#             raise e


# Настройки логирования
logging.basicConfig(level=logging.INFO,
                    format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger()


async def task(max_retries=1) -> None:
    """
    Логи метрики фетчатся только по дате, и при этом она не может быть сегодняшним днем.
    При ошибке задача будет повторно выполнена указанное количество раз.
    """
    counters = [74777590, 62401924, 87639453, 35641895, 62573437]  # TODO: remove from
    date_end = datetime.now(tz=timezone.utc).date() - timedelta(days=1)
    # date_start = await get_last_date() or date_end - timedelta(days=30)
    date_start = date_end - timedelta(days=30)

    logger.info(f"Начата задача с датами: {date_start} - {date_end}, счетчики: {counters}")

    for attempt in range(max_retries):
        try:
            logger.info(f"Попытка {attempt + 1}/{max_retries}")
            metrika_visits, metrika_events, roistat_orders = await asyncio.gather(
                get_metrika_visits(date_start=date_start, date_end=date_end, counters=counters),
                get_metrika_events(date_start=date_start, date_end=date_end, counters=counters),
                get_all_roistat_orders(date_start=date_start, date_end=date_end)
            )
            logger.info("Логи метрики и сделки успешно получены")
            print(metrika_events, metrika_visits)
            # await add_records(roistat_orders=roistat_orders, metrika_logs=metrika_visits)
            logger.info("Данные успешно добавлены в базу")
            return

        except Exception as e:
            logger.error(f'CRONJOB ERROR на попытке {attempt + 1}/{max_retries}: {e}', exc_info=True)
            if attempt == max_retries - 1:
                logger.error('Достигнуто максимальное количество попыток. Задача не выполнена.')
            await asyncio.sleep(1)  # Задержка перед повторной попыткой
