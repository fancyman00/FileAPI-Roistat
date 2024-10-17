from datetime import datetime, timedelta, timezone


def round_str_datetime(dt: str, format):
    datetime_obj = datetime.strptime(dt, format)
    if datetime_obj.second < 30:
        datetime_obj = datetime_obj - timedelta(seconds=datetime_obj.second)
    else:
        datetime_obj = datetime_obj + timedelta(seconds=60 - datetime_obj.second)
    return datetime_obj.strftime(format)


def round_datetime(dt: datetime):
    if dt.second < 30:
        dt = dt - timedelta(seconds=dt.second)
    else:
        dt = dt + timedelta(seconds=60 - dt.second)
    return dt


def roistat_str_to_datetime(dt: str):
    try:
        return datetime.strptime(dt, "%Y-%m-%dT%H:%M:%S.%fZ")
    except:
        pass
    try:
        return datetime.strptime(dt, "%Y-%m-%dT%H:%M:%S%z")
    except Exception as e:
        raise e


def roistat_datetime_to_metrika_date(dt: str):
    try:
        return dt.split('T')[0]
    except Exception as e:
        raise e


def metrika_datetime_to_roistat_datetime(dt: str):
    try:
        date_obj = datetime.strptime(dt, '%Y-%m-%d %H:%M:%S')
        date_obj = date_obj - timedelta(hours=3)  # metrika utc3 to roistat utc0
        date_obj = date_obj.replace(tzinfo=timezone.utc)  # set timezone for %z +0000
        date_obj = round_datetime(date_obj)
        return date_obj.strftime('%Y-%m-%dT%H:%M:%S%z')
    except Exception as e:
        raise e