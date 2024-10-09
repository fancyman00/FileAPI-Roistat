from datetime import datetime


def roistat_str_to_datetime(t: str):
    try:
        return datetime.strptime(t, "%Y-%m-%dT%H:%M:%S.%fZ")
    except:
        pass
    try:
        return datetime.strptime(t, "%Y-%m-%dT%H:%M:%S%z")
    except Exception as e:
        raise e