import os
from datetime import timedelta, datetime

from GetNewPatientApptCount import get_prescreen_count
from GetNewPatientTransportAppts import *


def is_date_friday(date):
    return date.weekday() == 4


def is_date_saturday(date):
    return date.weekday() == 5


def is_date_sunday(date):
    return date.weekday() == 6


def increment_date(date):
    date += timedelta(days=1)

    if is_date_saturday(date):
        date += timedelta(days=2)
    elif is_date_sunday(date):
        date += timedelta(days=1)

    return date


runtime = datetime.now()
if runtime.hour > 14:
    runtime = increment_date(runtime)

report = f"***** Report for {runtime.strftime('%A %m/%d')} *****\n\n"

report += get_prescreen_count(runtime)
report += '\n\n\n'

first_transport = get_transportation_for(runtime)
for patient in first_transport:
    report += patient + '\n'
report += '\n'

next_date = increment_date(runtime)

if is_date_friday(next_date):
    friday_transport = get_friday_transport(next_date)
    for patient in friday_transport:
        report += patient + '\n'
    report += '\n'
    next_date = increment_date(next_date)

next_transport = get_transportation_for(next_date)
while len(next_transport) == 0:
    next_date = increment_date(runtime)
    next_transport = get_transportation_for(next_date)

for patient in next_transport:
    report += patient + '\n'

with open('daily_report.txt', 'w') as file:
    file.write(report)

os.startfile('daily_report.txt')