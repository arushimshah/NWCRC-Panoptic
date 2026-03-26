import os
from datetime import timedelta, datetime

from GetNewPatientApptCount import get_prescreen_count
from GetNewPatientTransportAppts import *


def is_date_monday(date):
    return date.weekday() == 0

def is_date_tuesday(date):
    return date.weekday() == 1

def is_date_wednesday(date):
    return date.weekday() == 2

def is_date_thursday(date):
    return date.weekday() == 3

def is_date_friday(date):
    return date.weekday() == 4

runtime = datetime.now()
report = ""

if is_date_monday(runtime):
    target_dates = [runtime + timedelta(days=1)]
elif is_date_tuesday(runtime):
    target_dates = [runtime + timedelta(days=1)]
elif is_date_wednesday(runtime):
    target_dates = [runtime + timedelta(days=1)]
elif is_date_thursday(runtime):
    target_dates = [runtime + timedelta(days=1), runtime + timedelta(days=4)]
elif is_date_friday(runtime):
    target_dates = [runtime, runtime + timedelta(days=3)]
else:
    report = f"No report needed today ({runtime.strftime('%A')}).\n"
    with open('daily_report.txt', 'w') as file:
        file.write(report)
    os.startfile('daily_report.txt')
    exit()

for date in target_dates:
    report += f"***** Report for {date.strftime('%A %m/%d')} *****\n\n"
    report += get_prescreen_count(date)
    report += '\n\n'

    if is_date_friday(date):
        transport = get_friday_transport(date)
    else:
        transport = get_transportation_for(date)

    for patient in transport:
        report += patient + '\n'
    report += '\n'

with open('daily_report.txt', 'w') as file:
    file.write(report)

os.startfile('daily_report.txt')
