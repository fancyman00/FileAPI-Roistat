from datetime import datetime


def roistat_str_to_datetime(t: str):
    return datetime.strptime(t, "%Y-%m-%dT%H:%M:%S.%fZ")