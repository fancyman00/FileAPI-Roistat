import asyncio
from datetime import datetime

from app.config import get_config
from app.tools.http import post_request, get_request

settings = get_config()


async def get_roistat_orders(limit, offset, filters):
    """
    Ограничения по количеству запросов:

    Если передается extend":["visit"]:
    Если лимит строго больше 1000: 1 запрос в минуту.
    Если лимит строго больше 100: 5 запросов в минуту.
    Если лимит меньше 100: 10 запросов в минуту.
    Если не передается "extend":["visit"]:
    20 запросов в минуту.
    """
    try:
        response, data = await post_request(
            url=settings.roistat_deal_url,
            headers={'Api-key': settings.ROISTAT_API_KEY, 'Content-Type': 'application/json'},
            json={"filters": {"and": filters}, "extend": ['visit'], "limit": limit, "offset": offset}
        )
        if data['status'] == "success":
            return data
        if data['status'] == "error":
            raise Exception(data['description'])

    except Exception as e:
        raise e


async def get_all_roistat_orders(date_start: datetime, date_end: datetime):
    """ roistat api has 1 sec timeout between requests """
    filters = [["update_date", ">", date_start.strftime("%Y-%m-%dT%H:%M:%S%z")], ["update_date", "<", date_end]]

    total = 100000
    offset = 0
    limit = 10000
    roistat_orders = []
    while offset < total:
        if offset + limit > total:
            limit = total - offset
        response = await get_roistat_orders(limit=limit, offset=offset, filters=filters)
        total = response['total']
        offset += len(response['data'])
        roistat_orders.extend(response['data'])
        if offset < total:
            await asyncio.sleep(60)
    return roistat_orders


async def get_roistat_order_info(order_id: int):
    try:
        response, data = await get_request(
            url=f'https://cloud.roistat.com/api/v1/project/orders/{order_id}/info?project={settings.ROISTAT_PROJECT}',
            headers={'Api-key': settings.ROISTAT_API_KEY, 'Content-Type': 'application/json'},
        )
        if data['status'] == "success":
            return data
        if data['status'] == "error":
            raise Exception(data['description'])

    except Exception as e:
        raise e
