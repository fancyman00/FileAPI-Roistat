from datetime import datetime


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


def metrika_resp_datetime_to_roistat_datetime(dt: str):
    date_obj = datetime.strptime(dt, '%Y-%m-%d %H:%M:%S')

    return date_obj.strftime('%Y-%m-%dT%H:%M:%S.000Z')
