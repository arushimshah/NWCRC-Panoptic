import os
from datetime import datetime, timedelta

from GetNewPatientApptCount import get_prescreen_count
from GetNewPatientTransportAppts import *


def is_date_friday(date):
    return date.weekday() == 4


runtime = datetime.now()

report = f"***** Report for {runtime.strftime('%A %m/%d')} *****\n\n"

report += get_prescreen_count(runtime)
report += '\n\n\n'

first_transport = get_transportation_for(runtime)
for patient in first_transport:
    report += patient + '\n'
report += '\n'

next_date = runtime + (timedelta(days=3) if is_date_friday(runtime) else timedelta(days=1))
next_transport = get_transportation_for(next_date)
if not is_date_friday(next_date) and len(next_transport) != 0:
    for patient in next_transport:
        report += patient + '\n'

if is_date_friday(next_date):
    next_date += timedelta(days=3)
    next_transport = get_transportation_for(next_date)
    for patient in next_transport:
        report += patient + '\n'

with open('daily_report.txt', 'w') as file:
    file.write(report)

os.startfile('daily_report.txt')