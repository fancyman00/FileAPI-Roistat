import asyncio
import copy
import csv
import io
from datetime import datetime, timedelta, date
from functools import reduce
from itertools import chain
from typing import Generator, List, Dict, Union, Any
from urllib.parse import urlencode

import numpy as np

from app.config import get_config
from app.schemas.metrika import Event, Visit
from app.tools.format import metrika_datetime_to_roistat_datetime
from app.tools.http import post_request, get_request, get_and_download_request

settings = get_config()

import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def merge_metrika_log_results(results: List[Dict[tuple, Visit]]) -> Dict[tuple, Visit]:
    """Merge array of dicts, skipping any None values and merging valid dictionaries."""
    valid_results = filter(lambda x: isinstance(x, dict), results)
    return reduce(lambda acc, d: {**acc, **d}, valid_results, {})


async def get_metrika_logs(counter: int, **kwargs) -> List[Dict]:
    """Fetches metrika logs based on the provided parameters."""
    try:
        response, data = await post_request(
            url=f'{settings.METRIKA_API}/{counter}/logrequests?{urlencode(kwargs)}',
            headers={'Authorization': f'OAuth {settings.METRIKA_OAUTH_KEY}'}
        )

        if response.status != 200:
            raise Exception(data['message'])

        request_id = data['log_request']['request_id']

        downloaded_data = await wait_for_metrika_log_request_processing(request_id, counter)
        return parse_metrika_log_data(downloaded_data)

    except Exception as e:
        logger.exception(f'Error fetching metrika logs for counter {counter}: {e}')


async def wait_for_metrika_log_request_processing(request_id: int, counter: int):
    attempts = 0
    while attempts < 20:
        await asyncio.sleep(5)
        response, data = await get_request(
            url=f'{settings.METRIKA_API}/{counter}/logrequest/{request_id}',
            headers={'Authorization': f'OAuth {settings.METRIKA_OAUTH_KEY}'}
        )

        if data['log_request']['status'] == 'processed':
            response, downloaded_data = await get_and_download_request(
                url=f'{settings.METRIKA_API}/{counter}/logrequest/{request_id}/part/0/download',
                headers={'Authorization': f'OAuth {settings.METRIKA_OAUTH_KEY}'}
            )
            return downloaded_data

        attempts += 1

    raise TimeoutError("REQUEST TIMEOUT EXCEEDED")


def parse_metrika_log_data(downloaded_data: bytes) -> Generator:
    csv_stream = io.BytesIO(downloaded_data)
    csv_reader = csv.DictReader(io.TextIOWrapper(csv_stream, encoding='utf-8'), delimiter='\t')
    for row in csv_reader:
        yield row


def prepare_dates_for_log_requests(date_start: date, date_end: date,
                                   counter: int, source: str, fields: str) -> List:
    tasks = []
    local_date1 = copy.copy(date_start)

    while (date_end - local_date1).days >= 1:
        local_date2 = min(local_date1 + timedelta(days=365), date_end)
        tasks.append(get_metrika_logs(counter, date1=local_date1.strftime('%Y-%m-%d'),
                                      date2=local_date2.strftime('%Y-%m-%d'),
                                      source=source,
                                      fields=fields))
        local_date1 = local_date2 + timedelta(days=1)

    return tasks


async def get_all_metrika_logs(date_start: date, date_end: date,
                               counters: List[int], source: str, fields: str) -> Generator:
    tasks = [asyncio.gather(*prepare_dates_for_log_requests(date_start, date_end, counter, source, fields)) for counter
             in counters]
    return chain(*np.concatenate(await asyncio.gather(*tasks)))  # [[generator object]] -> generator object 0_0


async def get_metrika_visits(date_start: date, date_end: date,
                             counters: List[int]):
    logs = await get_all_metrika_logs(date_start, date_end, counters, fields=settings.METRIKA_VISITS_FIELDS,
                                      source='visits')
    if not logs:
        return None
    data_list = {}
    for log in logs:
        if log['ym:s:<attribution>SearchPhrase'] != '' and log['ym:s:clientID'] != '0':
            data_list[
                (log['ym:s:clientID'], metrika_datetime_to_roistat_datetime(log['ym:s:dateTimeUTC']))
            ] = Visit(client_id=log['ym:s:clientID'], search_phrase=log['ym:s:<attribution>SearchPhrase'],
                      start_url=log['ym:s:startURL'],
                      datetime=log['ym:s:dateTimeUTC'], watch_ids=log['ym:s:watchIDs'])
    return data_list


async def get_metrika_events(date_start: date, date_end: date,
                             counters: List[int]) -> List[Event] | None:
    logs = await get_all_metrika_logs(date_start, date_end, counters, fields=settings.METRIKA_EVENTS_FIELDS,
                                      source='hits')
    if not logs:
        return None
    return [Event(watch_id=log['ym:pv:watchID'], client_id=log['ym:pv:clientID'], page_view_id=log['ym:pv:pageViewID'],
                  datetime=log['ym:pv:dateTime'], goals_id=log['ym:pv:goalsID'], url=log['ym:pv:URL']) for log in logs
            if log != None]
