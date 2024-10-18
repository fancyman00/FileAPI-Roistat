# import asyncio
# from datetime import datetime, timedelta
#
# from app.services.metrika import get_all_metrika_logs, merge_metrika_log_results
# from app.services.roistat import get_all_roistat_orders
# from app.tools.format import roistat_datetime_to_metrika_date, round_str_datetime
#
# counters = [74777590, 62401924, 87639453, 35641895, 62573437]
#
#
# async def test():
#     filters = [["update_date", ">", "2024-04-15T00:00:00+0000"], ["update_date", "<", "2024-10-15T00:00:00+0000"]]
#
#     date1 = datetime.strptime(roistat_datetime_to_metrika_date(filters[0][2]), '%Y-%m-%d')
#     date2 = datetime.strptime(roistat_datetime_to_metrika_date(filters[1][2]), '%Y-%m-%d') - timedelta(days=1)
#
#     print(f'ROISTAT dates: {filters[0][2]} | {filters[1][2]}')
#     print(f'METRIKA dates: {date1} | {date2}')
#
#     logs = {}
#     tasks = []
#     for counter in counters:
#         tasks.append(get_all_metrika_logs(date1, date2, counter))
#     roistat_orders, metrika_logs = await asyncio.gather(get_all_roistat_orders(filters), asyncio.gather(*tasks))
#     print('Roistat:', len(roistat_orders))
#     logs = merge_metrika_log_results(list(metrika_logs))
#     print('Metrika:', len(logs))
#
#     request_count = 0
#     for item in roistat_orders:
#         if item['visit']:
#             metrika_client_id = item['visit']['metrika_client_id']
#             visit_date = round_str_datetime(item['visit']['date'], "%Y-%m-%dT%H:%M:%S%z")
#             request = logs.get((metrika_client_id, visit_date), None)
#             if request:
#                 request_count += 1
#
#     print(request_count)