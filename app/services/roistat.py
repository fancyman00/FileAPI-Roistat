import asyncio
import logging
from datetime import datetime, date
from typing import Union

from app.config import get_config
from app.tools.http import post_request, get_request

settings = get_config()

# Настройка логирования
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


async def get_roistat_orders(limit, offset, filters):
    """ Получение заказов Roistat с учётом ограничений по запросам и логированием ошибок. """
    try:
        response, data = await post_request(
            url=settings.roistat_deal_url,
            headers={'Api-key': settings.ROISTAT_API_KEY, 'Content-Type': 'application/json'},
            json={"filters": {"and": filters}, "extend": ['visit'], "limit": limit, "offset": offset}
        )
        if data['status'] == "success":
            return data
        elif data['status'] == "error":
            error_message = data['description']
            logger.error(f'Error fetching orders: {error_message}')
            raise Exception(error_message)

    except Exception as e:
        logger.exception(f'Error in get_roistat_orders (limit: {limit}, offset: {offset}): {e}')
        raise  # Возвращаем исключение для обработки в вызывающей функции


async def get_all_roistat_orders(date_start: Union[datetime, date], date_end: Union[datetime, date]):
    """ Получение всех заказов Roistat с учетом временных ограничений по запросам. """
    filters = [
        ["update_date", ">", date_start.strftime("%Y-%m-%dT%H:%M:%S%z")],
        ["update_date", "<", date_end.strftime("%Y-%m-%dT%H:%M:%S%z")]
    ]

    total = 0
    offset = 0
    limit = 10000
    roistat_orders = []

    initial_response = await get_roistat_orders(limit=limit, offset=offset, filters=filters)
    total = initial_response['total']
    roistat_orders.extend(initial_response['data'])

    offset += limit

    while offset < total:
        if offset + limit > total:
            limit = total - offset
        response = await get_roistat_orders(limit=limit, offset=offset, filters=filters)
        roistat_orders.extend(response['data'])
        offset += limit

        if offset < total:
            await asyncio.sleep(60)  # Задержка перед следующим запросом

    return roistat_orders


async def get_roistat_order_info(order_id: int):
    """ Получение информации о заказе Roistat. """
    try:
        response, data = await get_request(
            url=f'https://cloud.roistat.com/api/v1/project/orders/{order_id}/info?project={settings.ROISTAT_PROJECT}',
            headers={'Api-key': settings.ROISTAT_API_KEY, 'Content-Type': 'application/json'},
        )
        if data['status'] == "success":
            return data
        elif data['status'] == "error":
            error_message = data['description']
            logger.error(f'Error fetching order info for ID {order_id}: {error_message}')
            raise Exception(error_message)

    except Exception as e:
        logger.exception(f'Error in get_roistat_order_info (order_id: {order_id}): {e}')
        raise  # Возвращаем исключение для обработки в вызывающей функции
