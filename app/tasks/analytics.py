from datetime import datetime, timezone

from app.config import get_config
from app.database.session import AsyncSessionFactory
from app.models.analytics import Record
from app.tools.format import roistat_str_to_datetime
from app.tools.http import post

settings = get_config()


async def get_last_datetime():
    datetime_filter = None
    async with AsyncSessionFactory() as session:
        request = await Record.get_last(session)
        if request:
            datetime_filter = request.datetime
    return datetime_filter


# Ограничения по количеству запросов:
#
# Если передается extend":["visit"]:
# Если лимит строго больше 1000: 1 запрос в минуту.
# Если лимит строго больше 100: 5 запросов в минуту.
# Если лимит меньше 100: 10 запросов в минуту.
# Если не передается "extend":["visit"]:
# 20 запросов в минуту.
async def get_api_records(limit, offset, filters):
    try:
        response = await post(
            url=settings.roistat_deal_url,
            headers={'Api-key': settings.ROISTAT_API_KEY, 'Content-Type': 'application/json'},
            json={"filters": {"and": filters}, "extend": ['visit'], "limit": limit, "offset": offset}
        )
        if response['status'] == "success":
            return response
        if response['status'] == "error":
            raise Exception(response['description'])

    except Exception as e:
        print(e)
        raise Exception(f'Ошибка в {settings.roistat_visit_url}, offset: {offset}, limit: {limit}') from e


async def add_records(records):
    async with AsyncSessionFactory() as session:
        try:
            for item in records:
                if item['visit']:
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
            print(e)
            raise Exception(f'Ошибка при добавлении записей в бд, Record: {item}') from e


async def task():
    try:
        datetime_filter = await get_last_datetime()
        request_datetime = datetime.now(tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%S%z")
        print(request_datetime)
        filters = []
        if datetime_filter:
            filters.append(["update_date", ">", datetime_filter.strftime("%Y-%m-%dT%H:%M:%S%z")])
        else:
            filters.append(["update_date", ">", "2022-05-21T21:00:00+0000"])
        filters.append(["update_date", "<", request_datetime])
        total = None
        offset = 0
        limit = 10000
        while True:
            if total and offset + limit > total:
                limit = total - offset
            response = await get_api_records(limit=limit, offset=offset, filters=filters)
            await add_records(response['data'])
            if not total:
                total = response['total']
            offset += len(response['data'])
            if offset >= total:
                break
    except Exception as e:
        print(f'CRONJOB ERROR: {e}')
