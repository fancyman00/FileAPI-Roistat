import asyncio
import copy
import csv
import io
from datetime import datetime, timedelta
from functools import reduce
from urllib.parse import urlencode

from app.config import get_config
from app.tools.format import metrika_datetime_to_roistat_datetime
from app.tools.http import post_request, get_request, get_and_download_request

settings = get_config()


def merge_metrika_log_results(results: list) -> dict:
    """Merge array of dicts"""
    return reduce(lambda acc, d: acc | d, results, {})


async def get_metrika_logs(**kwargs):
    """Fetches metrika logs based on the provided parameters."""
    response, data = await post_request(
        url=f'{settings.metrika_api_url}/logrequests?{urlencode(kwargs)}',
        headers={'Authorization': f'OAuth {settings.METRIKA_OAUTH_KEY}'}
    )

    if response.status != 200:
        raise Exception(data['message'])

    request_id = data['log_request']['request_id']

    downloaded_data = await wait_for_metrika_log_request_processing(request_id)
    return parse_metrika_log_data(downloaded_data)


async def wait_for_metrika_log_request_processing(request_id):
    attempts = 0
    while attempts < 10:
        await asyncio.sleep(5)
        response, data = await get_request(
            url=f'{settings.metrika_api_url}/logrequest/{request_id}',
            headers={'Authorization': f'OAuth {settings.METRIKA_OAUTH_KEY}'}
        )

        if data['log_request']['status'] == 'processed':
            response, downloaded_data = await get_and_download_request(
                url=f'{settings.metrika_api_url}/logrequest/{request_id}/part/0/download',
                headers={'Authorization': f'OAuth {settings.METRIKA_OAUTH_KEY}'}
            )
            return downloaded_data

        attempts += 1

    raise TimeoutError("REQUEST TIMEOUT EXCEEDED")


def parse_metrika_log_data(downloaded_data: bytes) -> dict:
    csv_stream = io.BytesIO(downloaded_data)
    csv_reader = csv.DictReader(io.TextIOWrapper(csv_stream, encoding='utf-8'), delimiter='\t')

    data_list = {}
    for row in csv_reader:
        if row['ym:s:<attribution>SearchPhrase'] != '' and row['ym:s:clientID'] != '0':
            data_list[
                (row['ym:s:clientID'], metrika_datetime_to_roistat_datetime(row['ym:s:dateTimeUTC']))
            ] = row['ym:s:<attribution>SearchPhrase']

    return data_list


def prepare_dates_for_log_requests(date1: datetime, date2: datetime) -> list:
    tasks = []
    local_date1 = copy.copy(date1)

    while (date2 - local_date1).days >= 1:
        local_date2 = min(local_date1 + timedelta(days=365), date2)
        tasks.append(get_metrika_logs(date1=local_date1.strftime('%Y-%m-%d'),
                                      date2=local_date2.strftime('%Y-%m-%d'),
                                      source='visits',
                                      fields=settings.METRIKA_REQUESTS_FIELDS))
        local_date1 = local_date2 + timedelta(days=1)

    return tasks


async def get_all_metrika_logs(date1: datetime, date2: datetime) -> dict:
    tasks = prepare_dates_for_log_requests(date1, date2)
    results = await asyncio.gather(*tasks)
    return merge_metrika_log_results(results)
